"""
Configuration module for Women Safety Companion
Supports MySQL configuration, SQLite fallback, and CSV file sync.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

class Config:
    BASE_DIR = BASE_DIR
    DATA_DIR = DATA_DIR
    SECRET_KEY = os.environ.get("SECRET_KEY", "bmsce-women-safety-secret-key-2026")
    
    # CSV file paths (directly matching Chapter 3 of report)
    POLICE_CSV = os.path.join(DATA_DIR, "Police_station.csv")
    CRIME_CSV = os.path.join(DATA_DIR, "South_Crime_Details.csv")
    CONTACT_CSV = os.path.join(DATA_DIR, "CONTACT.csv")
    SOS_CSV = os.path.join(DATA_DIR, "SOS.csv")
    INCIDENTS_CSV = os.path.join(DATA_DIR, "incidents.csv")
    USERS_FILE = os.path.join(DATA_DIR, "users.json")
    SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
    
    # MySQL Database Settings
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DB = os.environ.get("MYSQL_DB", "women_safety_companion")
    
    # SQLite fallback database
    SQLITE_DB = os.path.join(DATA_DIR, "women_safety.db")
