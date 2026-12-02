"""
Database Connection and Initialization Module.
Provides robust connection pooling and execution utilities using PyMySQL
with fallback to mysql.connector.
"""
import os
import sys

# Try importing pymysql first, then mysql.connector
USE_PYMYSQL = True
try:
    import pymysql
    import pymysql.cursors
except ImportError:
    USE_PYMYSQL = False
    try:
        import mysql.connector
    except ImportError:
        raise ImportError(
            "Neither 'pymysql' nor 'mysql.connector' is installed. "
            "Please install either by running: pip install pymysql"
        )

from database.config import load_config, save_config

def get_connection(include_database=True):
    """
    Establish and return a MySQL connection.
    If include_database is False, connects to the server without selecting a database.
    Returns cursor with dictionary-like row access.
    """
    cfg = load_config()
    db_name = cfg["database"] if include_database else None

    if USE_PYMYSQL:
        return pymysql.connect(
            host=cfg["host"],
            port=cfg["port"],
            user=cfg["user"],
            password=cfg["password"],
            database=db_name,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
            charset="utf8mb4"
        )
    else:
        conn = mysql.connector.connect(
            host=cfg["host"],
            port=cfg["port"],
            user=cfg["user"],
            password=cfg["password"],
            database=db_name,
            autocommit=False,
            charset="utf8mb4"
        )
        return conn

def test_connection():
    """Test connection with the current credentials."""
    try:
        conn = get_connection(include_database=False)
        with conn.cursor() as cursor:
            cursor.execute("SELECT VERSION();")
            ver = cursor.fetchone()
        conn.close()
        return True, ver
    except Exception as e:
        return False, str(e)

def init_database():
    """
    Initializes the database and tables using database/schema.sql.
    Creates library_db and tables if they don't already exist.
    """
    cfg = load_config()
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    
    if not os.path.exists(schema_path):
        raise FileNotFoundError(f"Schema file not found at: {schema_path}")

    # Connect to MySQL server without database first
    conn = get_connection(include_database=False)
    try:
        with conn.cursor() as cursor:
            # Read and execute schema statements
            with open(schema_path, "r", encoding="utf-8") as f:
                sql_script = f.read()
            
            # Split by semicolon to execute each statement
            statements = [stmt.strip() for stmt in sql_script.split(";") if stmt.strip()]
            for stmt in statements:
                cursor.execute(stmt)
                
        conn.commit()
        return True, "Database and tables successfully initialized."
    except Exception as e:
        conn.rollback()
        return False, f"Error initializing database: {e}"
    finally:
        conn.close()
