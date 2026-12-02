"""
Configuration module for Database Settings.
Stores and loads MySQL connection parameters.
Supports db_config.json, environment variables, and fallback defaults.
"""
import os
import json

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "..", "db_config.json")

# Default values
DEFAULT_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "library_db"
}

def load_config():
    """Load configuration from db_config.json or environment variables."""
    config = DEFAULT_CONFIG.copy()
    
    # Check if db_config.json exists
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                config.update(saved)
        except Exception as e:
            print(f"[Warning] Error reading db_config.json: {e}")
            
    # Environment variables override config file
    config["host"] = os.getenv("MYSQL_HOST", config["host"])
    config["port"] = int(os.getenv("MYSQL_PORT", config["port"]))
    config["user"] = os.getenv("MYSQL_USER", config["user"])
    config["password"] = os.getenv("MYSQL_PASSWORD", config["password"])
    config["database"] = os.getenv("MYSQL_DATABASE", config["database"])
    
    return config

def save_config(host=None, port=None, user=None, password=None, database=None):
    """Save updated connection credentials to db_config.json."""
    config = load_config()
    if host is not None:
        config["host"] = host
    if port is not None:
        config["port"] = int(port)
    if user is not None:
        config["user"] = user
    if password is not None:
        config["password"] = password
    if database is not None:
        config["database"] = database
        
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
        return True
    except Exception as e:
        print(f"[Error] Failed to save configuration: {e}")
        return False
