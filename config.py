import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

class Config:
    """Flask and Database Configuration Settings."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_secret_key_change_in_production_2026')
    
    # PostgreSQL Configuration Defaults
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_NAME = os.environ.get('DB_NAME', 'hrms_db')
    DB_USER = os.environ.get('DB_USER', 'postgres')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'postgres')  # Change to your pgAdmin password
    DB_PORT = os.environ.get('DB_PORT', '5432')

def get_db_connection():
    """
    Establishes and returns a connection to the PostgreSQL database.
    Configured to return rows as dictionaries for easier data handling.
    """
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=Config.DB_PORT,
            cursor_factory=RealDictCursor
        )
        return conn
    except psycopg2.OperationalError as e:
        print(f"[ERROR] Could not connect to PostgreSQL database '{Config.DB_NAME}': {e}")
        return None