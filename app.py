"""
Women Safety Companion - Flask Web Application
Developed based on the B.M.S. College of Engineering Project Report.
Technologies: Python, Pandas, MySQL/SQLite, HTML, CSS, JavaScript.
"""

import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from config import Config
from database import db, hash_password
import appbackend

app = Flask(__name__)
app.config.from_object(Config)


# ---------------------------------------------------------------------
# Context Processor for Global Template Variables
# ---------------------------------------------------------------------
@app.context_processor
def inject_global_data():
    current_user = None
    if "username" in session:
        current_user = db.get_user_by_username(session["username"])
    return {
        "current_user": current_user,
        "is_logged_in": "username" in session,
        "db_status": db.get_status()
    }


# ---------------------------------------------------------------------
# Authentication Routes
# ---------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "warning")
            return render_template("login.html")

        valid, res = db.verify_login(username, password)
        if valid:
            session["username"] = res["username"]
            flash(f"Welcome back, {res.get('full_name') or res['username']}!", "success")
            return redirect(url_for("index"))
        else:
            flash(res, "danger")
            return render_template("login.html", username=username)

    return render_template("login.html")


@app.route("/register", methods=["POST"])
def register():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    blood_group = request.form.get("blood_group", "").strip()

    if not username or not password:
        flash("Username and password are required.", "warning")
        return redirect(url_for("login"))

    success, msg = db.register_user(
        username=username,
        password=password,
        full_name=full_name,
        email=email,
        phone=phone,
        address=address,
        blood_group=blood_group
    )

    if success:
        flash("Account created successfully! You can now log in.", "success")
        return redirect(url_for("login"))
    else:
        flash(f"Registration failed: {msg}", "danger")
        return redirect(url_for("login"))


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been securely logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------
# Profile Route
# ---------------------------------------------------------------------
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "username" not in session:
        flash("Please log in to manage your profile.", "info")
        return redirect(url_for("login"))

    username = session["username"]
    user = db.get_user_by_username(username)

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        blood_group = request.form.get("blood_group", "").strip()
        medical_notes = request.form.get("medical_notes", "").strip()

        ok, msg = db.update_profile(username, full_name, email, phone, address, blood_group, medical_notes)
        if ok:
            flash("Profile updated successfully!", "success")
        else:
            flash(f"Error updating profile: {msg}", "danger")
        return redirect(url_for("profile"))

    return render_template("profile.html", user=user)


# ---------------------------------------------------------------------
# Main Dashboard & Emergency SOS Page
# ---------------------------------------------------------------------
@app.route("/")
def index():
    username = session.get("username", "Guest User")
    contacts = db.get_contacts(session["username"]) if "username" in session else []
    return render_template("index.html", contacts=contacts, username=username)


# ---------------------------------------------------------------------
# Nearest Police Stations
# ---------------------------------------------------------------------
@app.route("/police")
def police_stations():
    query_area = request.args.get("area", "").strip()
    if query_area:
        stations = appbackend.search_stations_by_area(query_area)
    else:
        stations = db.get_all_police_stations()
    return render_template("police_stations.html", stations=stations, query_area=query_area)


# ---------------------------------------------------------------------
# Emergency Contacts Management
# ---------------------------------------------------------------------
@app.route("/contacts")
def contacts():
    if "username" not in session:
        flash("Please log in to manage emergency contacts.", "info")
        return redirect(url_for("login"))

    user_contacts = db.get_contacts(session["username"])
    return render_template("contacts.html", contacts=user_contacts)


# ---------------------------------------------------------------------
# Crime Search & Analytics
# ---------------------------------------------------------------------
@app.route("/crime-stats")
def crime_stats():
    keyword = request.args.get("q", "").strip()
    crime_list = appbackend.search_crime(keyword)
    hotspots = appbackend.crime_hotspots(top_n=8)
    time_data = appbackend.unsafe_time_analysis()
    station_stats = appbackend.crime_by_station()
    
    return render_template(
        "crime_stats.html",
        crimes=crime_list,
        keyword=keyword,
        hotspots=hotspots,
        time_data=time_data,
        station_stats=station_stats
    )


# ---------------------------------------------------------------------
# Incident Logging
# ---------------------------------------------------------------------
@app.route("/incidents", methods=["GET", "POST"])
def incidents():
    username = session.get("username", "Guest User")

    if request.method == "POST":
        area = request.form.get("area", "").strip()
        crime_type = request.form.get("crime_type", "").strip()
        severity = request.form.get("severity", "Medium")
        description = request.form.get("description", "").strip()
        date_str = request.form.get("incident_date", "")
        time_str = request.form.get("incident_time", "")

        if not area or not description:
            flash("Please specify the area and provide an incident description.", "warning")
        else:
            ok, res = db.add_incident(
                username=username,
                area=area,
                crime_type=crime_type,
                description=description,
                severity=severity,
                date_str=date_str,
                time_str=time_str
            )
            if ok:
                flash("Incident recorded successfully in database and CSV.", "success")
                return redirect(url_for("incidents"))
            else:
                flash(f"Failed to record incident: {res}", "danger")

    user_incidents = db.get_incidents(session["username"] if "username" in session else None)
    return render_template("incidents.html", incidents=user_incidents)


# ---------------------------------------------------------------------
# Reports & Analytical Summaries (Pandas)
# ---------------------------------------------------------------------
@app.route("/reports")
def reports():
    username = session.get("username", None)
    report_data = appbackend.generate_safety_report(username)
    return render_template("reports.html", report=report_data)


# ---------------------------------------------------------------------
# Safety Resources & Guide
# ---------------------------------------------------------------------
@app.route("/guide")
def safety_guide():
    return render_template("safety_guide.html")


# =====================================================================
# REST API Endpoints (For Asynchronous JavaScript / AJAX UI)
# =====================================================================
@app.route("/api/sos/trigger", methods=["POST"])
def api_sos_trigger():
    data = request.get_json() or {}
    username = session.get("username", "Anonymous User")
    location_text = data.get("location_text", "Current GPS Position")
    lat = data.get("latitude", 0.0)
    lon = data.get("longitude", 0.0)
    msg = data.get("message", "")
    battery = data.get("battery_level", "")

    result = appbackend.sos_trigger(
        username=username,
        location_text=location_text,
        lat=lat,
        lon=lon,
        custom_message=msg,
        battery_level=battery
    )
    return jsonify(result)


@app.route("/api/police/nearest", methods=["POST"])
def api_nearest_police():
    data = request.get_json() or {}
    lat = data.get("latitude")
    lon = data.get("longitude")
    if lat is None or lon is None:
        return jsonify({"error": "Latitude and Longitude are required"}), 400

    stations = appbackend.find_nearest_stations(lat, lon, limit=5)
    return jsonify({"stations": stations})


@app.route("/api/police/search")
def api_search_police():
    area = request.args.get("area", "")
    stations = appbackend.search_stations_by_area(area)
    return jsonify({"stations": stations})


@app.route("/api/crime/risk-score", methods=["POST", "GET"])
def api_risk_score():
    if request.method == "POST":
        data = request.get_json() or {}
        lat = data.get("latitude")
        lon = data.get("longitude")
        area = data.get("area")
    else:
        lat = request.args.get("lat")
        lon = request.args.get("lon")
        area = request.args.get("area")

    if lat and lon:
        res = appbackend.simple_risk_score(lat, lon)
    elif area:
        res = appbackend.simple_risk_score_area(area)
    else:
        res = {"score": 30, "level": "Low", "advice": "Please provide area or coordinates."}

    return jsonify(res)


@app.route("/api/contacts/add", methods=["POST"])
def api_add_contact():
    if "username" not in session:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    data = request.get_json() or {}
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    relation = data.get("relation", "Guardian").strip()

    ok, msg = db.add_contact(session["username"], name, phone, email, relation)
    return jsonify({"success": ok, "message": msg})


@app.route("/api/contacts/delete", methods=["POST"])
def api_delete_contact():
    if "username" not in session:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    data = request.get_json() or {}
    contact_id = data.get("id")
    if not contact_id:
        return jsonify({"success": False, "error": "Missing contact id"}), 400

    ok, msg = db.delete_contact(contact_id, session["username"])
    return jsonify({"success": ok, "message": msg})


@app.route("/api/db-status")
def api_db_status():
    return jsonify(db.get_status())


if __name__ == "__main__":
    print("=" * 60)
    print("Women Safety Companion Web Application Starting...")
    print(f"Database Backend: {db.get_status()['mode']}")
    print("Serving at: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=False)
