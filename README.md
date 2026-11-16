# 🛡️ Women Safety Companion - Web Application

An advanced, full-stack personal safety platform developed based on the **B.M.S. College of Engineering (BMSCE)** AAT Project Report by **G. Srujana (1BM23IS089)**, **Gargi B R (1BM23IS093)**, and **Harshita K.S (1BM22IS103)** under the Department of Information Science and Engineering.

---

## 🌟 Key Features

### 1. 🚨 Rapid Emergency SOS Hub
* **One-Click Instant SOS Trigger**: Pulsing emergency alert button with real-time GPS coordinates (Latitude, Longitude, Accuracy).
* **Automated Emergency Dispatch**: Formats pre-configured emergency SMS and WhatsApp links with embedded Google Maps pin.
* **Offline Web Audio Siren**: Synthesized high-decibel police alarm siren running entirely client-side via Web Audio API.
* **Discreet Fake Call Simulator**: Escape uncomfortable or threatening situations with a simulated incoming phone call interface.

### 2. 🚓 Nearest Police Stations & Haversine Distance
* **Bengaluru South Focus**: Includes detailed directory for Basavanagudi, VV Puram, Jayanagar, Banashankari, JP Nagar, Hanumanthnagar, Shankarapuram, and more.
* **Area Search**: Exact and partial match search across South Bangalore jurisdictions.
* **Haversine Distance Calculator**: Real-time distance measurement (in km) from user's current GPS position to each police station.
* **Interactive Leaflet Map**: Visual station markers with one-click directions and direct dialing.

### 3. 📊 Pandas Crime Analytics & Risk Scoring Engine
* **`crime_hotspots()`**: Top crime hotspots ranked by frequency and weighted severity.
* **`unsafe_time_analysis()`**: 24-hour temporal distribution identifying peak danger windows (10 PM - 4 AM) using Pandas datetime manipulation.
* **`simple_risk_score(lat, lon)`**: Empirical safety index (0–100 scale) calculated from crime proximity, station distance, and time of day.
* **`crime_by_station()`**: Jurisdiction case aggregation.
* **`search_crime(kw)`**: Fast keyword matching across incident types, areas, and descriptions.

### 4. 👥 Emergency Contacts Manager
* Add, edit, and delete trusted guardians with input validation (regex checks for phone numbers and email).
* One-click direct call and WhatsApp ping for testing.
* Synced with both MySQL database and `CONTACT.csv`.

### 5. 📝 Incident Logging & Safety Journal
* Record harassment, eve-teasing, stalking, or suspicious loitering.
* Auto-fills current date and time.
* Securely stored in MySQL and `incidents.csv`.

### 6. 📈 Comprehensive Analytical Reports
* Pandas-generated statistical summary of incidents recorded, alert frequency, and regional indicators.
* Clean printable layout (`window.print()`) and CSV export.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| **Backend Web Server** | Python 3, Flask REST API |
| **Data Processing & Analytics** | Pandas, NumPy |
| **Relational Database** | MySQL (with SQLite seamless fallback & CSV sync) |
| **Frontend UI** | HTML5, CSS3, JavaScript (ES6+) |
| **Styling & Icons** | Bootstrap 5, FontAwesome 6 |
| **Interactive Maps** | Leaflet.js & OpenStreetMap |
| **Data Visualization** | Chart.js |
| **Audio Engine** | Web Audio API (Client-side Synthesizer) |

---

## 📂 Project Structure

```
WomenSafetyCompanion/
│
├── app.py                     # Main Flask web application
├── appbackend.py              # Analytical engine (Pandas, Haversine, SOS, Crime Search)
├── database.py                # Database manager (MySQL with SQLite fallback & CSV sync)
├── config.py                  # Database & application configuration
├── setup_db.py                # Database setup & verification script
├── schema.sql                 # MySQL schema & table definitions
├── run_app.bat                # Windows 1-click launcher
├── requirements.txt           # Python dependencies
│
├── data/                      # CSV datasets matching project report
│   ├── Police_station.csv     # Police stations with coordinates & contacts
│   ├── South_Crime_Details.csv# Crime records (Area, Type, Station, Date, Time, etc.)
│   ├── CONTACT.csv            # Emergency contacts storage
│   ├── SOS.csv                # SOS log records
│   ├── incidents.csv          # User reported incidents
│   └── women_safety.db        # SQLite relational database
│
├── static/
│   ├── css/
│   │   └── style.css          # Sleek safety theme
│   └── js/
│       └── app.js             # Geolocation, Web Audio Siren, SOS dispatch
│
├── templates/
│   ├── base.html              # Layout, navbar, helpline banner, fake call modal
│   ├── index.html             # SOS trigger centerpiece & quick access
│   ├── login.html             # User login & registration
│   ├── police_stations.html   # Police stations search & Leaflet map
│   ├── contacts.html          # Emergency contacts manager
│   ├── crime_stats.html       # Hotspots, unsafe time charts, risk score
│   ├── incidents.html         # Incident logging & safety journal
│   ├── reports.html           # Comprehensive Pandas analytical report
│   ├── profile.html           # User safety profile
│   └── safety_guide.html      # Helplines, legal rights, and guidelines
│
└── tests/
    └── test_app.py            # Unit test suite (9 tests passing)
```

---

## 🚀 How to Run

### Step 1: Open Terminal in the project directory
```powershell
cd "c:\Users\G srujana\OneDrive\Desktop\WomenSafetyCompanion"
```

### Step 2: Start the Web Application
```powershell
python app.py
```
Or simply double-click `run_app.bat`.

### Step 3: Open in Browser
Visit: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🗄️ MySQL Database Setup (Optional)

The application includes an **intelligent dual-engine database layer**:
* By default, it operates out-of-the-box using the embedded relational SQLite engine and keeps all 5 CSV files synchronized.
* To use your local MySQL server:
  1. Open MySQL Workbench, XAMPP, or MySQL Command Line.
  2. Run the provided SQL script:
     ```sql
     SOURCE schema.sql;
     ```
  3. Install PyMySQL:
     ```powershell
     pip install pymysql cryptography
     ```
  4. The application automatically detects MySQL and connects to database `women_safety_companion`!

---

## 🧪 Running Unit Tests
To verify all backend analytical routines and API endpoints:
```powershell
python -m unittest discover -s tests -v
```
All 9 unit tests cover password hashing, Haversine formula, Pandas hotspots, unsafe time analysis, risk score computation, station searches, SOS logging, and web routes.
