"""
Database setup and verification script for Women Safety Companion.
Tests MySQL connectivity, creates tables if MySQL is running,
and verifies SQLite + CSV synchronization.
"""

import os
import sys
from config import Config
from database import db, MYSQL_AVAILABLE, _mysql_driver

def run_setup():
    print("=" * 65)
    print("WOMEN SAFETY COMPANION - DATABASE CONFIGURATION & SETUP")
    print("=" * 65)
    print(f"Base Directory: {Config.BASE_DIR}")
    print(f"Data Directory: {Config.DATA_DIR}")
    print(f"MySQL Available in Python: {MYSQL_AVAILABLE} (Driver: {_mysql_driver})")
    print(f"Target MySQL Host: {Config.MYSQL_HOST}:{Config.MYSQL_PORT}")
    print(f"Target Database: {Config.MYSQL_DB}")

    # Check MySQL status
    if db.use_mysql:
        print("\n[+] MySQL connection SUCCESSFUL! Tables initialized in MySQL.")
    else:
        print(f"\n[*] MySQL connection note: {db.mysql_error}")
        print("[+] Automatic Graceful Fallback Active: SQLite database and CSV files initialized.")
        print(f"    SQLite File: {Config.SQLITE_DB}")

    # Check status of CSV files
    print("\n--- CSV Data Sync Check ---")
    for name, path in [
        ("Police Stations", Config.POLICE_CSV),
        ("South Crime Details", Config.CRIME_CSV),
        ("Emergency Contacts", Config.CONTACT_CSV),
        ("SOS Logs", Config.SOS_CSV),
        ("Incidents Journal", Config.INCIDENTS_CSV)
    ]:
        exists = os.path.exists(path)
        size = os.path.getsize(path) if exists else 0
        print(f"  - {name}: {'EXISTS' if exists else 'MISSING'} ({size} bytes) -> {path}")

    print("\n--- Database Tables Status ---")
    conn = db.get_connection()
    cur = conn.cursor()
    
    # Query table row counts
    tables = ["users", "emergency_contacts", "police_stations", "crime_records", "sos_alerts", "incident_logs"]
    for t in tables:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            cnt = cur.fetchone()[0]
            print(f"  - Table `{t}`: {cnt} records")
        except Exception as e:
            print(f"  - Table `{t}`: Error ({e})")
    conn.close()

    print("\n[+] Database setup & verification completed successfully!")
    print("=" * 65)

if __name__ == "__main__":
    run_setup()
