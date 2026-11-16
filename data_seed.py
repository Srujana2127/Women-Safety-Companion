"""
Data generator to populate initial CSV datasets and police station data
matching the BMSCE Women Safety Companion project specifications.
"""
import os
import pandas as pd
import datetime
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# 1. Police Station Data (Bengaluru South focus, near BMSCE Bull Temple Road)
police_stations = [
    {
        "POLICE STATION": "Basavanagudi Police Station",
        "AREA": "Basavanagudi",
        "PHONE": "080-22942548",
        "ADDRESS": "Bull Temple Road, Basavanagudi, Bengaluru - 560019",
        "LATITUDE": 12.9432,
        "LONGITUDE": 77.5738
    },
    {
        "POLICE STATION": "South Women Police Station",
        "AREA": "Basavanagudi",
        "PHONE": "080-22942555",
        "ADDRESS": "Near BMS College, Basavanagudi, Bengaluru - 560004",
        "LATITUDE": 12.9450,
        "LONGITUDE": 77.5720
    },
    {
        "POLICE STATION": "VV Puram Police Station",
        "AREA": "VV Puram",
        "PHONE": "080-22942549",
        "ADDRESS": "K.R. Road, Visvesvarapuram, Bengaluru - 560004",
        "LATITUDE": 12.9515,
        "LONGITUDE": 77.5750
    },
    {
        "POLICE STATION": "Hanumanthnagar Police Station",
        "AREA": "Hanumanthnagar",
        "PHONE": "080-22942550",
        "ADDRESS": "Subbarama Chetty Road, Hanumanthnagar, Bengaluru - 560019",
        "LATITUDE": 12.9372,
        "LONGITUDE": 77.5582
    },
    {
        "POLICE STATION": "Shankarapuram Police Station",
        "AREA": "Shankarapuram",
        "PHONE": "080-22942551",
        "ADDRESS": "Pampa Mahakavi Road, Shankarapuram, Bengaluru - 560004",
        "LATITUDE": 12.9520,
        "LONGITUDE": 77.5680
    },
    {
        "POLICE STATION": "Jayanagar Police Station",
        "AREA": "Jayanagar",
        "PHONE": "080-22942552",
        "ADDRESS": "4th Block, 9th Main Road, Jayanagar, Bengaluru - 560011",
        "LATITUDE": 12.9298,
        "LONGITUDE": 77.5834
    },
    {
        "POLICE STATION": "Banashankari Police Station",
        "AREA": "Banashankari",
        "PHONE": "080-22942553",
        "ADDRESS": "2nd Stage, Banashankari, Bengaluru - 560070",
        "LATITUDE": 12.9150,
        "LONGITUDE": 77.5735
    },
    {
        "POLICE STATION": "JP Nagar Police Station",
        "AREA": "JP Nagar",
        "PHONE": "080-22942554",
        "ADDRESS": "2nd Phase, 15th Cross Road, JP Nagar, Bengaluru - 560078",
        "LATITUDE": 12.9063,
        "LONGITUDE": 77.5855
    },
    {
        "POLICE STATION": "Chamarajpet Police Station",
        "AREA": "Chamarajpet",
        "PHONE": "080-22942556",
        "ADDRESS": "5th Main Road, Chamarajpet, Bengaluru - 560018",
        "LATITUDE": 12.9602,
        "LONGITUDE": 77.5661
    },
    {
        "POLICE STATION": "Girinagar Police Station",
        "AREA": "Girinagar",
        "PHONE": "080-22942557",
        "ADDRESS": "1st Phase, Girinagar, Bengaluru - 560085",
        "LATITUDE": 12.9388,
        "LONGITUDE": 77.5385
    },
    {
        "POLICE STATION": "Wilson Garden Police Station",
        "AREA": "Wilson Garden",
        "PHONE": "080-22942558",
        "ADDRESS": "10th Cross, Wilson Garden, Bengaluru - 560027",
        "LATITUDE": 12.9460,
        "LONGITUDE": 77.5950
    },
    {
        "POLICE STATION": "Siddapura Police Station",
        "AREA": "Siddapura",
        "PHONE": "080-22942559",
        "ADDRESS": "Lalbagh Fort Road, Siddapura, Bengaluru - 560011",
        "LATITUDE": 12.9370,
        "LONGITUDE": 77.5910
    },
    {
        "POLICE STATION": "Tilaknagar Police Station",
        "AREA": "Tilaknagar",
        "PHONE": "080-22942560",
        "ADDRESS": "East End Main Rd, Jayanagar 9th Block, Bengaluru - 560041",
        "LATITUDE": 12.9265,
        "LONGITUDE": 77.5985
    },
    {
        "POLICE STATION": "Kumaraswamy Layout Police Station",
        "AREA": "Kumaraswamy Layout",
        "PHONE": "080-22942561",
        "ADDRESS": "14th Main Rd, KS Layout, Bengaluru - 560078",
        "LATITUDE": 12.9050,
        "LONGITUDE": 77.5590
    },
    {
        "POLICE STATION": "Subramanyapura Police Station",
        "AREA": "Subramanyapura",
        "PHONE": "080-22942562",
        "ADDRESS": "Uttarahalli Main Rd, Subramanyapura, Bengaluru - 560061",
        "LATITUDE": 12.8950,
        "LONGITUDE": 77.5420
    }
]

df_police = pd.DataFrame(police_stations)
df_police.to_csv(os.path.join(DATA_DIR, "Police_station.csv"), index=False)
print("Saved Police_station.csv with", len(df_police), "records.")

# 2. South Crime Details Data
crime_types = [
    "Street Harassment / Eve Teasing",
    "Stalking",
    "Chain Snatching / Robbery",
    "Assault / Molestation Attempt",
    "Cyber Harassment & Threat",
    "Suspicious Following",
    "Domestic Incident Alert"
]

areas_pool = [
    ("Basavanagudi", "Basavanagudi Police Station", 12.9432, 77.5738),
    ("VV Puram", "VV Puram Police Station", 12.9515, 77.5750),
    ("Hanumanthnagar", "Hanumanthnagar Police Station", 12.9372, 77.5582),
    ("Shankarapuram", "Shankarapuram Police Station", 12.9520, 77.5680),
    ("Jayanagar", "Jayanagar Police Station", 12.9298, 77.5834),
    ("Banashankari", "Banashankari Police Station", 12.9150, 77.5735),
    ("JP Nagar", "JP Nagar Police Station", 12.9063, 77.5855),
    ("Chamarajpet", "Chamarajpet Police Station", 12.9602, 77.5661),
    ("Girinagar", "Girinagar Police Station", 12.9388, 77.5385),
    ("Wilson Garden", "Wilson Garden Police Station", 12.9460, 77.5950),
    ("Siddapura", "Siddapura Police Station", 12.9370, 77.5910),
    ("Tilaknagar", "Tilaknagar Police Station", 12.9265, 77.5985),
    ("Kumaraswamy Layout", "Kumaraswamy Layout Police Station", 12.9050, 77.5590)
]

severities = ["Low", "Medium", "High", "Critical"]

# Fixed seed for reproducibility
random.seed(42)

crimes_data = []
start_date = datetime.date(2026, 1, 1)

# Generate 120 diverse records representing crime incidents across South Bangalore
descriptions = [
    "Unidentified person making offensive comments near bus stop",
    "Individual persistently following female student after evening classes",
    "Bike-borne individuals snatching handbag near isolated alleyway",
    "Verbal threats and intimidating behavior near metro station exit",
    "Harassing phone calls and unauthorized photo sharing",
    "Suspicious group loitering in poorly lit parking area",
    "Aggressive eve-teasing reported by college commuters",
    "Attempted bag-snatching near market intersection at dusk",
    "Motorcycle rider following pedestrian along poorly lit lane",
    "Inappropriate conduct reported inside shared transit point"
]

for i in range(1, 131):
    area_info = random.choice(areas_pool)
    area_name, station_name, lat_base, lon_base = area_info
    c_type = random.choice(crime_types)
    sev = random.choices(severities, weights=[0.25, 0.40, 0.25, 0.10])[0]
    
    # Skew times toward late evening/night hours for realistic unsafe time patterns
    hour = random.choices(
        list(range(24)),
        weights=[3, 2, 2, 1, 1, 1, 2, 3, 4, 4, 3, 3, 4, 4, 5, 6, 8, 10, 14, 16, 15, 12, 8, 5]
    )[0]
    minute = random.randint(0, 59)
    time_str = f"{hour:02d}:{minute:02d}:00"
    
    day_offset = random.randint(0, 310)
    c_date = start_date + datetime.timedelta(days=day_offset)
    
    # Minor jitter around area center
    lat = round(lat_base + random.uniform(-0.007, 0.007), 5)
    lon = round(lon_base + random.uniform(-0.007, 0.007), 5)
    
    desc = random.choice(descriptions) + f" in {area_name}."
    
    crimes_data.append({
        "CRIME ID": f"CR-{2026000 + i}",
        "CRIME TYPE": c_type,
        "AREA": area_name,
        "POLICE STATION": station_name,
        "DATE": c_date.strftime("%Y-%m-%d"),
        "TIME": time_str,
        "SEVERITY": sev,
        "LATITUDE": lat,
        "LONGITUDE": lon,
        "DESCRIPTION": desc
    })

df_crime = pd.DataFrame(crimes_data)
df_crime.to_csv(os.path.join(DATA_DIR, "South_Crime_Details.csv"), index=False)
print("Saved South_Crime_Details.csv with", len(df_crime), "records.")

# 3. CONTACT.csv
contacts_init = [
    {
        "ID": 1,
        "USERNAME": "srujana",
        "NAME": "Mom",
        "PHONE": "+919845012345",
        "EMAIL": "mom.srujana@example.com",
        "RELATION": "Mother"
    },
    {
        "ID": 2,
        "USERNAME": "srujana",
        "NAME": "Harshita KS",
        "PHONE": "+919876543210",
        "EMAIL": "harshita@example.com",
        "RELATION": "Friend / College"
    },
    {
        "ID": 3,
        "USERNAME": "srujana",
        "NAME": "Gargi BR",
        "PHONE": "+919988776655",
        "EMAIL": "gargi@example.com",
        "RELATION": "Friend / Project Partner"
    },
    {
        "ID": 4,
        "USERNAME": "harshita810",
        "NAME": "Father",
        "PHONE": "+919448123456",
        "EMAIL": "father.harshita@example.com",
        "RELATION": "Father"
    }
]
df_contact = pd.DataFrame(contacts_init)
df_contact.to_csv(os.path.join(DATA_DIR, "CONTACT.csv"), index=False)
print("Saved CONTACT.csv.")

# 4. SOS.csv
sos_init = [
    {
        "SOS_ID": "SOS-1001",
        "USERNAME": "srujana",
        "TIMESTAMP": "2026-11-14 21:45:10",
        "LOCATION_TEXT": "Near BMS College Bull Temple Road, Basavanagudi",
        "LATITUDE": 12.9432,
        "LONGITUDE": 77.5738,
        "MESSAGE": "Feeling unsafe, observed two individuals following from bus terminal.",
        "STATUS": "Resolved"
    },
    {
        "SOS_ID": "SOS-1002",
        "USERNAME": "harshita810",
        "TIMESTAMP": "2026-11-15 22:15:30",
        "LOCATION_TEXT": "Jayanagar 4th Block Complex, Near Metro Pillar 120",
        "LATITUDE": 12.9298,
        "LONGITUDE": 77.5834,
        "MESSAGE": "Urgent assistance requested. Street lights are out and auto not available.",
        "STATUS": "Dispatched"
    }
]
df_sos = pd.DataFrame(sos_init)
df_sos.to_csv(os.path.join(DATA_DIR, "SOS.csv"), index=False)
print("Saved SOS.csv.")

# 5. incidents.csv
incidents_init = [
    {
        "INCIDENT_ID": "INC-501",
        "USERNAME": "srujana",
        "DATE": "2026-11-10",
        "TIME": "19:30:00",
        "AREA": "Basavanagudi",
        "CRIME_TYPE": "Street Harassment / Eve Teasing",
        "SEVERITY": "Medium",
        "DESCRIPTION": "Group of youths passing lewd remarks outside Gandhi Bazaar junction.",
        "STATUS": "Logged"
    },
    {
        "INCIDENT_ID": "INC-502",
        "USERNAME": "harshita810",
        "DATE": "2026-11-12",
        "TIME": "21:10:00",
        "AREA": "Jayanagar",
        "CRIME_TYPE": "Stalking",
        "SEVERITY": "High",
        "DESCRIPTION": "Black motorcycle following on 11th Main Road for over 500 meters.",
        "STATUS": "Reported to Police"
    }
]
df_inc = pd.DataFrame(incidents_init)
df_inc.to_csv(os.path.join(DATA_DIR, "incidents.csv"), index=False)
print("Saved incidents.csv.")
print("All initial datasets created successfully!")
