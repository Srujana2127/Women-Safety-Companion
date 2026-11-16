"""
appbackend.py - Core Analytical & Processing Engine for Women Safety Companion
Directly implements all backend features from the BMSCE Project Report:
- Crime hotspots analysis using Pandas
- Crime by police station metrics
- Unsafe time window analysis (time-series / hourly breakdown)
- Simple risk score calculation based on geographic proximity & time
- Crime searching by area/keyword
- Haversine distance calculations
- Contact management backend
- Emergency SOS dispatch backend
- Data analysis & summary report generation
"""

import os
import math
import datetime
import pandas as pd
import numpy as np
from config import Config
from database import db

# Global DataFrames cached in memory
_df_crime = None
_df_police = None
_df_contacts = None
_df_sos = None
_df_incidents = None


def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees) in kilometers.
    Mentioned in project report Page 14.
    """
    try:
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
    except (ValueError, TypeError):
        return 9999.0

    # Convert decimal degrees to radians
    phi1, lambda1, phi2, lambda2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    dphi = phi2 - phi1
    dlambda = lambda2 - lambda1
    
    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371.0 # Radius of earth in kilometers
    return round(c * r, 2)


def load_files(crime_csv=None, contact_csv=None, sos_csv=None, police_csv=None):
    """
    Load CSV files into Pandas DataFrames.
    Directly mirrors load_files(...) from report Page 13.
    """
    global _df_crime, _df_police, _df_contacts, _df_sos, _df_incidents

    crime_path = crime_csv or Config.CRIME_CSV
    police_path = police_csv or Config.POLICE_CSV
    contact_path = contact_csv or Config.CONTACT_CSV
    sos_path = sos_csv or Config.SOS_CSV
    incidents_path = Config.INCIDENTS_CSV

    if os.path.exists(crime_path):
        _df_crime = pd.read_csv(crime_path)
    else:
        _df_crime = pd.DataFrame(columns=[
            "CRIME ID", "CRIME TYPE", "AREA", "POLICE STATION", 
            "DATE", "TIME", "SEVERITY", "LATITUDE", "LONGITUDE", "DESCRIPTION"
        ])

    if os.path.exists(police_path):
        _df_police = pd.read_csv(police_path)
        # Normalize columns as shown in report Page 15
        cols = {c.lower(): c for c in _df_police.columns}
        if "police station" in cols and "area" in cols:
            _df_police.rename(columns={cols["police station"]: "POLICE STATION", cols["area"]: "AREA"}, inplace=True)
    else:
        _df_police = pd.DataFrame(columns=["POLICE STATION", "AREA", "PHONE", "ADDRESS", "LATITUDE", "LONGITUDE"])

    if os.path.exists(contact_path):
        _df_contacts = pd.read_csv(contact_path)
    else:
        _df_contacts = pd.DataFrame(columns=["ID", "USERNAME", "NAME", "PHONE", "EMAIL", "RELATION"])

    if os.path.exists(sos_path):
        _df_sos = pd.read_csv(sos_path)
    else:
        _df_sos = pd.DataFrame(columns=["SOS_ID", "USERNAME", "TIMESTAMP", "LOCATION_TEXT", "LATITUDE", "LONGITUDE", "MESSAGE", "STATUS"])

    if os.path.exists(incidents_path):
        _df_incidents = pd.read_csv(incidents_path)
    else:
        _df_incidents = pd.DataFrame(columns=["INCIDENT_ID", "USERNAME", "DATE", "TIME", "AREA", "CRIME_TYPE", "SEVERITY", "DESCRIPTION", "STATUS"])

    return True


# Initialize on import
load_files()


def get_crime_df():
    global _df_crime
    if _df_crime is None or len(_df_crime) == 0:
        load_files()
    return _df_crime


def get_police_df():
    global _df_police
    if _df_police is None or len(_df_police) == 0:
        load_files()
    return _df_police


# ---------------------------------------------------------------------
# 1. CRIME HOTSPOTS ANALYSIS (Pandas)
# ---------------------------------------------------------------------
def crime_hotspots(top_n=10):
    """
    Computes top crime hotspot areas using Pandas grouping and sorting.
    Report Page 14 / 18.
    """
    df = get_crime_df()
    if df.empty:
        return []

    # Group by Area and calculate total incidents, severe incidents count
    hotspot_series = df.groupby("AREA").size().reset_index(name="TOTAL_INCIDENTS")
    
    # Calculate severity weights: Critical=4, High=3, Medium=2, Low=1
    severity_map = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
    df["WEIGHT"] = df["SEVERITY"].map(severity_map).fillna(2)
    
    weighted_scores = df.groupby("AREA")["WEIGHT"].sum().reset_index(name="RISK_WEIGHT")
    top_types = df.groupby(["AREA", "CRIME TYPE"]).size().reset_index(name="COUNT")
    top_types = top_types.sort_values(["AREA", "COUNT"], ascending=[True, False]).drop_duplicates(subset=["AREA"])
    top_types.rename(columns={"CRIME TYPE": "COMMON_CRIME"}, inplace=True)

    # Merge statistics
    merged = pd.merge(hotspot_series, weighted_scores, on="AREA")
    merged = pd.merge(merged, top_types[["AREA", "COMMON_CRIME"]], on="AREA", how="left")
    
    # Sort descending by risk weight and total incidents
    merged = merged.sort_values(by=["RISK_WEIGHT", "TOTAL_INCIDENTS"], ascending=False)
    
    return merged.head(top_n).to_dict(orient="records")


# ---------------------------------------------------------------------
# 2. CRIME BY STATION ANALYSIS (Pandas)
# ---------------------------------------------------------------------
def crime_by_station():
    """
    Returns incident statistics grouped by police station.
    Report Page 14 / 18.
    """
    df = get_crime_df()
    if df.empty:
        return []

    grouped = df.groupby("POLICE STATION").agg(
        TOTAL_CASES=("CRIME ID", "count"),
        AREAS_COVERED=("AREA", lambda x: ", ".join(sorted(x.unique()))),
        HIGH_SEVERITY_CASES=("SEVERITY", lambda x: sum(x.isin(["High", "Critical"])))
    ).reset_index()

    grouped = grouped.sort_values(by="TOTAL_CASES", ascending=False)
    return grouped.to_dict(orient="records")


# ---------------------------------------------------------------------
# 3. UNSAFE TIME ANALYSIS (Pandas)
# ---------------------------------------------------------------------
def unsafe_time_analysis():
    """
    Analyzes which times of day and days of the week have the highest frequency
    of incidents, highlighting high-risk windows.
    Report Page 14 / 18 / 20.
    """
    df = get_crime_df().copy()
    if df.empty:
        return {"hourly": [], "windows": [], "days": []}

    # Extract Hour
    def extract_hour(val):
        try:
            return int(str(val).split(":")[0])
        except Exception:
            return 12

    df["HOUR"] = df["TIME"].apply(extract_hour)

    # Hourly distribution (0 to 23)
    hourly_counts = df.groupby("HOUR").size().reindex(range(24), fill_value=0).reset_index(name="INCIDENT_COUNT")
    hourly_counts["LABEL"] = hourly_counts["HOUR"].apply(lambda h: f"{h:02d}:00 - {h+1:02d}:00")

    # Time Windows
    def categorize_window(hour):
        if 22 <= hour or hour < 4:
            return "Late Night (10 PM - 4 AM) [HIGH RISK]"
        elif 4 <= hour < 8:
            return "Early Morning (4 AM - 8 AM)"
        elif 8 <= hour < 16:
            return "Daytime (8 AM - 4 PM) [MODERATE RISK]"
        elif 16 <= hour < 22:
            return "Evening / Dusk (4 PM - 10 PM) [ELEVATED RISK]"
        return "Daytime"

    df["TIME_WINDOW"] = df["HOUR"].apply(categorize_window)
    window_counts = df.groupby("TIME_WINDOW").size().reset_index(name="COUNT")
    window_counts["PERCENTAGE"] = ((window_counts["COUNT"] / len(df)) * 100).round(1)
    window_counts = window_counts.sort_values(by="COUNT", ascending=False)

    # Day of Week analysis
    try:
        df["DATE_DT"] = pd.to_datetime(df["DATE"], errors="coerce")
        df["DAY_OF_WEEK"] = df["DATE_DT"].dt.day_name()
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        days_counts = df.groupby("DAY_OF_WEEK").size().reindex(days_order, fill_value=0).reset_index(name="COUNT")
    except Exception:
        days_counts = pd.DataFrame(columns=["DAY_OF_WEEK", "COUNT"])

    return {
        "hourly": hourly_counts.to_dict(orient="records"),
        "windows": window_counts.to_dict(orient="records"),
        "days": days_counts.to_dict(orient="records")
    }


# ---------------------------------------------------------------------
# 4. SIMPLE RISK SCORE (Pandas + Haversine)
# ---------------------------------------------------------------------
def simple_risk_score(lat, lon, current_hour=None):
    """
    Computes an empirical safety risk score (0 to 100, where higher is riskier)
    based on proximity to past incidents, time of day, and distance to nearest police station.
    Report Page 14 / 18.
    """
    df = get_crime_df()
    if df.empty:
        return {"score": 25, "level": "Low", "description": "Insufficient local crime data available."}

    try:
        lat, lon = float(lat), float(lon)
    except (ValueError, TypeError):
        return {"score": 50, "level": "Medium", "description": "Invalid coordinates provided."}

    if current_hour is None:
        current_hour = datetime.datetime.now().hour

    # Calculate distance to all recorded crimes
    distances = []
    for _, row in df.iterrows():
        try:
            d = haversine(lat, lon, row["LATITUDE"], row["LONGITUDE"])
            distances.append((d, row["SEVERITY"]))
        except Exception:
            continue

    if not distances:
        return {"score": 20, "level": "Low", "description": "Quiet area with no recorded incidents."}

    # Crimes within 1.5 km
    nearby_1_5km = [sev for dist, sev in distances if dist <= 1.5]
    nearby_3km = [sev for dist, sev in distances if dist <= 3.0]

    # Base proximity score
    base_score = min(len(nearby_1_5km) * 12 + len(nearby_3km) * 4, 60)

    # Time factor: Night times (21:00 to 05:00) increase vulnerability
    if 22 <= current_hour or current_hour < 4:
        time_multiplier = 1.4
    elif 19 <= current_hour < 22 or 4 <= current_hour < 6:
        time_multiplier = 1.2
    else:
        time_multiplier = 0.85

    # Station distance factor
    stations = find_nearest_stations(lat, lon, limit=1)
    nearest_station_km = stations[0]["distance_km"] if stations else 5.0
    station_factor = min(nearest_station_km * 3.5, 15)

    final_score = int(min(max(base_score * time_multiplier + station_factor, 10), 98))

    if final_score < 35:
        level = "Low"
        alert_class = "success"
        advice = "Area has historically low incident reports. Normal situational awareness recommended."
    elif final_score < 65:
        level = "Moderate"
        alert_class = "warning"
        advice = "Moderate activity recorded. Stay on well-lit main roads and keep emergency contacts ready."
    else:
        level = "High"
        alert_class = "danger"
        advice = "Caution: Elevated incident reports or night hours in this zone. Travel accompanied and keep SOS active."

    return {
        "score": final_score,
        "level": level,
        "alert_class": alert_class,
        "advice": advice,
        "nearby_crimes_count": len(nearby_1_5km),
        "nearest_station": stations[0]["POLICE STATION"] if stations else "South Division",
        "station_distance_km": nearest_station_km
    }


def simple_risk_score_area(area_name, current_hour=None):
    """Fallback risk score by area name."""
    df = get_crime_df()
    if df.empty or not area_name:
        return {"score": 30, "level": "Low", "advice": "Standard safety precautions."}

    area_crimes = df[df["AREA"].str.lower() == str(area_name).strip().lower()]
    if area_crimes.empty:
        # Check partial
        area_crimes = df[df["AREA"].str.lower().str.contains(str(area_name).strip().lower())]

    if area_crimes.empty:
        return {"score": 25, "level": "Low", "advice": "No recent incidents recorded for this specific area."}

    lat = area_crimes["LATITUDE"].mean()
    lon = area_crimes["LONGITUDE"].mean()
    return simple_risk_score(lat, lon, current_hour)


# ---------------------------------------------------------------------
# 5. SEARCH CRIME (Pandas)
# ---------------------------------------------------------------------
def search_crime(keyword=""):
    """
    Search crime records by keyword across Area, Crime Type, Description, Station.
    Report Page 14 / 18.
    """
    df = get_crime_df()
    if df.empty:
        return []

    if not keyword or not str(keyword).strip():
        return df.head(30).to_dict(orient="records")

    kw = str(keyword).strip().lower()
    mask = (
        df["AREA"].astype(str).str.lower().str.contains(kw) |
        df["CRIME TYPE"].astype(str).str.lower().str.contains(kw) |
        df["DESCRIPTION"].astype(str).str.lower().str.contains(kw) |
        df["POLICE STATION"].astype(str).str.lower().str.contains(kw)
    )
    results = df[mask]
    return results.to_dict(orient="records")


# ---------------------------------------------------------------------
# 6. NEAREST POLICE STATIONS & AREA SEARCH
# ---------------------------------------------------------------------
def find_nearest_stations(user_lat, user_lon, limit=5):
    """
    Finds the closest police stations to user's coordinates using Haversine formula.
    """
    df = get_police_df()
    if df.empty:
        return []

    stations_list = []
    for _, row in df.iterrows():
        st_lat = row.get("LATITUDE", 0.0)
        st_lon = row.get("LONGITUDE", 0.0)
        dist = haversine(user_lat, user_lon, st_lat, st_lon)
        st_dict = row.to_dict()
        st_dict["distance_km"] = dist
        stations_list.append(st_dict)

    stations_list.sort(key=lambda x: x["distance_km"])
    return stations_list[:limit]


def search_stations_by_area(area_keyword=""):
    """
    Search police stations by area (exact and partial match).
    Report Page 15 / 17:
    filtered = df_stations[df_stations['AREA'].str.lower() == area]
    partial = df_stations[df_stations['AREA'].str.lower().str.contains(area)]
    """
    df = get_police_df()
    if df.empty:
        return []

    if not area_keyword or not str(area_keyword).strip():
        return df.to_dict(orient="records")

    area_query = str(area_keyword).strip().lower()
    
    # Exact match first
    exact = df[df["AREA"].astype(str).str.lower() == area_query]
    if not exact.empty:
        return exact.to_dict(orient="records")

    # Partial match
    partial = df[df["AREA"].astype(str).str.lower().str.contains(area_query)]
    return partial.to_dict(orient="records")


# ---------------------------------------------------------------------
# 7. EMERGENCY SOS TRIGGER & DISPATCH BACKEND
# ---------------------------------------------------------------------
def sos_trigger(username, location_text, lat=0.0, lon=0.0, custom_message="", battery_level=""):
    """
    Processes an Emergency SOS Trigger.
    Report Page 14 / 19.
    Records alert in database & CSV, determines nearest police station,
    formats SMS/WhatsApp emergency alert message with Google Maps pin.
    """
    success, res = db.record_sos(
        username=username,
        location_text=location_text,
        latitude=lat,
        longitude=lon,
        message=custom_message,
        battery_level=battery_level
    )

    if not success:
        return {"success": False, "error": str(res)}

    # Fetch user's registered emergency contacts
    contacts = db.get_contacts(username)

    # Google Maps URL
    maps_url = f"https://www.google.com/maps?q={lat},{lon}" if (lat and lon) else ""
    
    # Predefined emergency alert message format
    alert_msg = (
        f"EMERGENCY SOS ALERT!\n"
        f"Sender: {username}\n"
        f"Time: {res.get('timestamp')}\n"
        f"Location: {location_text}\n"
    )
    if maps_url:
        alert_msg += f"GPS Map: {maps_url}\n"
    if custom_message:
        alert_msg += f"Note: {custom_message}\n"
    alert_msg += "I need immediate help! Please call me or alert police."

    # Find nearest station
    nearest_station = None
    if lat and lon:
        nearest = find_nearest_stations(lat, lon, limit=1)
        if nearest:
            nearest_station = nearest[0]

    return {
        "success": True,
        "sos_code": res.get("sos_code"),
        "timestamp": res.get("timestamp"),
        "location": location_text,
        "latitude": lat,
        "longitude": lon,
        "maps_url": maps_url,
        "alert_text": alert_msg,
        "contacts_count": len(contacts),
        "contacts": contacts,
        "nearest_station": nearest_station
    }


# ---------------------------------------------------------------------
# 8. ANALYTICAL SUMMARY & REPORT GENERATION (Pandas)
# ---------------------------------------------------------------------
def generate_safety_report(username=None):
    """
    Pandas is used to generate analytical summaries:
    - Total incidents recorded
    - Frequency of alerts
    - Recently updated contact
    - Most active days/times (Pandas time logs)
    - Incident trends and safety indices
    Report Page 10 / 20.
    """
    df_crime = get_crime_df()
    
    # 1. User Incidents & Overall Incidents
    incidents = db.get_incidents(username)
    total_user_incidents = len(incidents)

    # 2. Alerts frequency
    sos_history = db.get_sos_history(username)
    total_alerts = len(sos_history)

    # 3. Contacts overview
    contacts = db.get_contacts(username) if username else []
    total_contacts = len(contacts)

    # 4. Crime dataset statistics
    total_crimes = len(df_crime)
    top_hotspot = df_crime["AREA"].mode()[0] if not df_crime.empty else "N/A"
    most_common_crime = df_crime["CRIME TYPE"].mode()[0] if not df_crime.empty else "N/A"

    # 5. Time window breakdown
    time_analysis = unsafe_time_analysis()

    return {
        "username": username or "All Users",
        "report_generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_incidents_recorded": total_user_incidents,
        "frequency_of_alerts": total_alerts,
        "registered_contacts": total_contacts,
        "contacts_list": contacts,
        "total_city_crimes_analyzed": total_crimes,
        "primary_hotspot_area": top_hotspot,
        "most_common_threat": most_common_crime,
        "time_analysis": time_analysis,
        "recent_incidents": incidents[:5],
        "recent_sos_alerts": sos_history[:5]
    }
