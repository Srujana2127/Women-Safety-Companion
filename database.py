"""
Database management layer for Women Safety Companion.
Provides seamless integration with MySQL (via pymysql or mysql.connector)
and automatic graceful fallback to SQLite and CSV synchronization.
"""
import os
import json
import sqlite3
import hashlib
import datetime
from config import Config

# Attempt to import MySQL connectors
MYSQL_AVAILABLE = False
_mysql_driver = None

try:
    import pymysql
    MYSQL_AVAILABLE = True
    _mysql_driver = "pymysql"
except ImportError:
    try:
        import mysql.connector
        MYSQL_AVAILABLE = True
        _mysql_driver = "mysql.connector"
    except ImportError:
        MYSQL_AVAILABLE = False
        _mysql_driver = None


def hash_password(password: str) -> str:
    """Hash password using SHA-256 matching the project report."""
    if not password:
        return ""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


class DatabaseManager:
    def __init__(self):
        self.use_mysql = False
        self.mysql_error = None
        self._check_mysql_connection()
        self._init_sqlite()
        self._seed_initial_data()

    def _check_mysql_connection(self):
        """Check if MySQL server is reachable and configured."""
        if not MYSQL_AVAILABLE:
            self.mysql_error = "MySQL driver (pymysql or mysql.connector) not installed."
            self.use_mysql = False
            return

        try:
            if _mysql_driver == "pymysql":
                conn = pymysql.connect(
                    host=Config.MYSQL_HOST,
                    port=Config.MYSQL_PORT,
                    user=Config.MYSQL_USER,
                    password=Config.MYSQL_PASSWORD,
                    connect_timeout=2
                )
                with conn.cursor() as cur:
                    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}`")
                conn.select_db(Config.MYSQL_DB)
                self.use_mysql = True
                conn.close()
            elif _mysql_driver == "mysql.connector":
                import mysql.connector
                conn = mysql.connector.connect(
                    host=Config.MYSQL_HOST,
                    port=Config.MYSQL_PORT,
                    user=Config.MYSQL_USER,
                    password=Config.MYSQL_PASSWORD,
                    connection_timeout=2
                )
                cur = conn.cursor()
                cur.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}`")
                conn.database = Config.MYSQL_DB
                self.use_mysql = True
                conn.close()
        except Exception as e:
            self.mysql_error = str(e)
            self.use_mysql = False

    def get_connection(self):
        """Returns active database connection (MySQL if available, otherwise SQLite)."""
        if self.use_mysql:
            try:
                if _mysql_driver == "pymysql":
                    return pymysql.connect(
                        host=Config.MYSQL_HOST,
                        port=Config.MYSQL_PORT,
                        user=Config.MYSQL_USER,
                        password=Config.MYSQL_PASSWORD,
                        database=Config.MYSQL_DB,
                        cursorclass=pymysql.cursors.DictCursor,
                        autocommit=True
                    )
            except Exception:
                # Fall back to sqlite if MySQL connection drops
                pass
        
        # SQLite connection
        conn = sqlite3.connect(Config.SQLITE_DB)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_sqlite(self):
        """Initialize SQLite tables mirroring the MySQL schema."""
        conn = sqlite3.connect(Config.SQLITE_DB)
        cur = conn.cursor()
        
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT DEFAULT '',
            email TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            address TEXT DEFAULT '',
            blood_group TEXT DEFAULT '',
            medical_notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS emergency_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT DEFAULT '',
            relation TEXT DEFAULT 'Guardian',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS police_stations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station_name TEXT NOT NULL,
            area TEXT NOT NULL,
            phone TEXT DEFAULT '',
            address TEXT DEFAULT '',
            latitude REAL,
            longitude REAL
        );

        CREATE TABLE IF NOT EXISTS crime_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crime_id TEXT UNIQUE NOT NULL,
            crime_type TEXT NOT NULL,
            area TEXT NOT NULL,
            police_station TEXT DEFAULT '',
            crime_date TEXT NOT NULL,
            crime_time TEXT NOT NULL,
            severity TEXT DEFAULT 'Medium',
            latitude REAL,
            longitude REAL,
            description TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS sos_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sos_code TEXT UNIQUE NOT NULL,
            username TEXT NOT NULL,
            location_text TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            message TEXT DEFAULT '',
            status TEXT DEFAULT 'Triggered',
            battery_level TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS incident_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_code TEXT UNIQUE NOT NULL,
            username TEXT NOT NULL,
            incident_date TEXT NOT NULL,
            incident_time TEXT NOT NULL,
            area TEXT NOT NULL,
            crime_type TEXT NOT NULL,
            severity TEXT DEFAULT 'Medium',
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Logged',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()
        conn.close()

    def _seed_initial_data(self):
        """Seed demo users, contacts, and import initial data from CSV if database is empty."""
        conn = sqlite3.connect(Config.SQLITE_DB)
        cur = conn.cursor()
        
        # Check if users exist
        cur.execute("SELECT COUNT(*) FROM users")
        user_count = cur.fetchone()[0]
        if user_count == 0:
            pw_hash = hash_password("admin123")
            users_to_seed = [
                ("srujana", pw_hash, "G. Srujana", "srujana@bmsce.ac.in", "+919845012345", "Basavanagudi, Bengaluru", "O+"),
                ("harshita810", pw_hash, "Harshita K.S", "harshita@bmsce.ac.in", "+919876543210", "Jayanagar, Bengaluru", "B+")
            ]
            cur.executemany("""
            INSERT INTO users (username, password_hash, full_name, email, phone, address, blood_group)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, users_to_seed)
            conn.commit()

        # Seed contacts from CONTACT.csv if table empty
        cur.execute("SELECT COUNT(*) FROM emergency_contacts")
        if cur.fetchone()[0] == 0 and os.path.exists(Config.CONTACT_CSV):
            import pandas as pd
            df = pd.read_csv(Config.CONTACT_CSV)
            for _, row in df.iterrows():
                cur.execute("""
                INSERT INTO emergency_contacts (username, name, phone, email, relation)
                VALUES (?, ?, ?, ?, ?)
                """, (
                    str(row.get("USERNAME", "srujana")),
                    str(row.get("NAME", "")),
                    str(row.get("PHONE", "")),
                    str(row.get("EMAIL", "")),
                    str(row.get("RELATION", "Guardian"))
                ))
            conn.commit()

        # Seed police stations from Police_station.csv if table empty
        cur.execute("SELECT COUNT(*) FROM police_stations")
        if cur.fetchone()[0] == 0 and os.path.exists(Config.POLICE_CSV):
            import pandas as pd
            df = pd.read_csv(Config.POLICE_CSV)
            for _, row in df.iterrows():
                cur.execute("""
                INSERT INTO police_stations (station_name, area, phone, address, latitude, longitude)
                VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    str(row.get("POLICE STATION", "")),
                    str(row.get("AREA", "")),
                    str(row.get("PHONE", "")),
                    str(row.get("ADDRESS", "")),
                    float(row.get("LATITUDE", 0.0)),
                    float(row.get("LONGITUDE", 0.0))
                ))
            conn.commit()

        # Seed crime records from South_Crime_Details.csv if table empty
        cur.execute("SELECT COUNT(*) FROM crime_records")
        if cur.fetchone()[0] == 0 and os.path.exists(Config.CRIME_CSV):
            import pandas as pd
            df = pd.read_csv(Config.CRIME_CSV)
            for _, row in df.iterrows():
                cur.execute("""
                INSERT INTO crime_records (crime_id, crime_type, area, police_station, crime_date, crime_time, severity, latitude, longitude, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(row.get("CRIME ID", "")),
                    str(row.get("CRIME TYPE", "")),
                    str(row.get("AREA", "")),
                    str(row.get("POLICE STATION", "")),
                    str(row.get("DATE", "")),
                    str(row.get("TIME", "")),
                    str(row.get("SEVERITY", "Medium")),
                    float(row.get("LATITUDE", 0.0)),
                    float(row.get("LONGITUDE", 0.0)),
                    str(row.get("DESCRIPTION", ""))
                ))
            conn.commit()

        # Seed SOS logs from SOS.csv
        cur.execute("SELECT COUNT(*) FROM sos_alerts")
        if cur.fetchone()[0] == 0 and os.path.exists(Config.SOS_CSV):
            import pandas as pd
            df = pd.read_csv(Config.SOS_CSV)
            for _, row in df.iterrows():
                cur.execute("""
                INSERT INTO sos_alerts (sos_code, username, location_text, latitude, longitude, message, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(row.get("SOS_ID", "")),
                    str(row.get("USERNAME", "srujana")),
                    str(row.get("LOCATION_TEXT", "")),
                    float(row.get("LATITUDE", 0.0)),
                    float(row.get("LONGITUDE", 0.0)),
                    str(row.get("MESSAGE", "")),
                    str(row.get("STATUS", "Resolved"))
                ))
            conn.commit()

        # Seed incidents from incidents.csv
        cur.execute("SELECT COUNT(*) FROM incident_logs")
        if cur.fetchone()[0] == 0 and os.path.exists(Config.INCIDENTS_CSV):
            import pandas as pd
            df = pd.read_csv(Config.INCIDENTS_CSV)
            for _, row in df.iterrows():
                cur.execute("""
                INSERT INTO incident_logs (incident_code, username, incident_date, incident_time, area, crime_type, severity, description, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(row.get("INCIDENT_ID", "")),
                    str(row.get("USERNAME", "srujana")),
                    str(row.get("DATE", "")),
                    str(row.get("TIME", "")),
                    str(row.get("AREA", "")),
                    str(row.get("CRIME_TYPE", "")),
                    str(row.get("SEVERITY", "Medium")),
                    str(row.get("DESCRIPTION", "")),
                    str(row.get("STATUS", "Logged"))
                ))
            conn.commit()

        conn.close()

    # User operations
    def get_user_by_username(self, username):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None

    def register_user(self, username, password, full_name="", email="", phone="", address="", blood_group=""):
        if not username or not password:
            return False, "Username and password are required."
        
        if self.get_user_by_username(username):
            return False, "Username already exists. Please choose another."

        pw_hash = hash_password(password)
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            INSERT INTO users (username, password_hash, full_name, email, phone, address, blood_group)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (username, pw_hash, full_name, email, phone, address, blood_group))
            conn.commit()
            conn.close()
            return True, "User registered successfully!"
        except Exception as e:
            conn.close()
            return False, str(e)

    def verify_login(self, username, password):
        user = self.get_user_by_username(username)
        if not user:
            return False, "User not found. Please register."
        
        pw_hash = hash_password(password)
        if user["password_hash"] == pw_hash:
            return True, user
        return False, "Incorrect password."

    def update_profile(self, username, full_name, email, phone, address, blood_group="", medical_notes=""):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            UPDATE users 
            SET full_name = ?, email = ?, phone = ?, address = ?, blood_group = ?, medical_notes = ?
            WHERE username = ?
            """, (full_name, email, phone, address, blood_group, medical_notes, username))
            conn.commit()
            conn.close()
            return True, "Profile updated successfully."
        except Exception as e:
            conn.close()
            return False, str(e)

    # Emergency Contacts
    def get_contacts(self, username):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM emergency_contacts WHERE username = ? ORDER BY id DESC", (username,))
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def add_contact(self, username, name, phone, email="", relation="Guardian"):
        if not name or not phone:
            return False, "Contact name and phone number are required."
        
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            INSERT INTO emergency_contacts (username, name, phone, email, relation)
            VALUES (?, ?, ?, ?, ?)
            """, (username, name, phone, email, relation))
            conn.commit()
            conn.close()
            self._sync_contacts_csv()
            return True, "Emergency contact added successfully."
        except Exception as e:
            conn.close()
            return False, str(e)

    def update_contact(self, contact_id, username, name, phone, email, relation):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            UPDATE emergency_contacts
            SET name = ?, phone = ?, email = ?, relation = ?
            WHERE id = ? AND username = ?
            """, (name, phone, email, relation, contact_id, username))
            conn.commit()
            conn.close()
            self._sync_contacts_csv()
            return True, "Contact updated successfully."
        except Exception as e:
            conn.close()
            return False, str(e)

    def delete_contact(self, contact_id, username):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM emergency_contacts WHERE id = ? AND username = ?", (contact_id, username))
            conn.commit()
            conn.close()
            self._sync_contacts_csv()
            return True, "Contact deleted successfully."
        except Exception as e:
            conn.close()
            return False, str(e)

    def _sync_contacts_csv(self):
        """Keep CONTACT.csv synced for compatibility with report code."""
        try:
            import pandas as pd
            conn = self.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id as ID, username as USERNAME, name as NAME, phone as PHONE, email as EMAIL, relation as RELATION FROM emergency_contacts")
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            df = pd.DataFrame(rows)
            df.to_csv(Config.CONTACT_CSV, index=False)
        except Exception:
            pass

    # SOS Alert Operations
    def record_sos(self, username, location_text, latitude=0.0, longitude=0.0, message="", battery_level=""):
        now = datetime.datetime.now()
        sos_code = f"SOS-{now.strftime('%Y%m%d%H%M%S%f')}"
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            INSERT INTO sos_alerts (sos_code, username, location_text, latitude, longitude, message, status, battery_level)
            VALUES (?, ?, ?, ?, ?, ?, 'Triggered', ?)
            """, (sos_code, username, location_text, latitude, longitude, message, battery_level))
            conn.commit()
            conn.close()
            self._sync_sos_csv()
            return True, {"sos_code": sos_code, "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")}
        except Exception as e:
            conn.close()
            return False, str(e)

    def get_sos_history(self, username=None):
        conn = self.get_connection()
        cur = conn.cursor()
        if username:
            cur.execute("SELECT * FROM sos_alerts WHERE username = ? ORDER BY created_at DESC", (username,))
        else:
            cur.execute("SELECT * FROM sos_alerts ORDER BY created_at DESC")
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def _sync_sos_csv(self):
        try:
            import pandas as pd
            conn = self.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT sos_code as SOS_ID, username as USERNAME, created_at as TIMESTAMP, location_text as LOCATION_TEXT, latitude as LATITUDE, longitude as LONGITUDE, message as MESSAGE, status as STATUS FROM sos_alerts")
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            df = pd.DataFrame(rows)
            df.to_csv(Config.SOS_CSV, index=False)
        except Exception:
            pass

    # Incident Logging
    def add_incident(self, username, area, crime_type, description, severity="Medium", date_str=None, time_str=None):
        now = datetime.datetime.now()
        date_val = date_str or now.strftime("%Y-%m-%d")
        time_val = time_str or now.strftime("%H:%M:%S")
        inc_code = f"INC-{now.strftime('%Y%m%d%H%M%S%f')}"

        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
            INSERT INTO incident_logs (incident_code, username, incident_date, incident_time, area, crime_type, severity, description, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Logged')
            """, (inc_code, username, date_val, time_val, area, crime_type, severity, description))
            conn.commit()
            conn.close()
            self._sync_incidents_csv()
            return True, {"incident_code": inc_code}
        except Exception as e:
            conn.close()
            return False, str(e)

    def get_incidents(self, username=None):
        conn = self.get_connection()
        cur = conn.cursor()
        if username:
            cur.execute("SELECT * FROM incident_logs WHERE username = ? ORDER BY created_at DESC", (username,))
        else:
            cur.execute("SELECT * FROM incident_logs ORDER BY created_at DESC")
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def _sync_incidents_csv(self):
        try:
            import pandas as pd
            conn = self.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT incident_code as INCIDENT_ID, username as USERNAME, incident_date as DATE, incident_time as TIME, area as AREA, crime_type as CRIME_TYPE, severity as SEVERITY, description as DESCRIPTION, status as STATUS FROM incident_logs")
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            df = pd.DataFrame(rows)
            df.to_csv(Config.INCIDENTS_CSV, index=False)
        except Exception:
            pass

    # Police stations
    def get_all_police_stations(self):
        conn = self.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM police_stations ORDER BY area ASC")
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    # DB Status
    def get_status(self):
        return {
            "mode": "MySQL" if self.use_mysql else "SQLite (Local Embedded / Fallback)",
            "mysql_available": MYSQL_AVAILABLE,
            "mysql_driver": _mysql_driver,
            "mysql_error": self.mysql_error,
            "database_name": Config.MYSQL_DB if self.use_mysql else Config.SQLITE_DB
        }


# Global singleton database instance
db = DatabaseManager()
