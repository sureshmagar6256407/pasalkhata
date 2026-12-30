import os
from pathlib import Path
import pymssql
from dotenv import load_dotenv

# Always load .env from the same folder as database.py (server/.env)
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

def get_db_connection():
    """
    Establishes and returns a connection to the Docker MSSQL database.
    """
    server = os.getenv("DB_SERVER")
    port = int(os.getenv("DB_PORT") or 1433)
    database = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    if not server or not database or not user or not password:
        raise ValueError("Missing required database credentials in the .env file.")

    try:
        conn = pymssql.connect(
            server=server,
            port=port,
            user=user,
            password=password,
            database=database,
            as_dict=True
        )
        return conn
    except pymssql.Error as e:
        print(f"Database Connection Error: {e}")
        raise Exception("Failed to connect to the MSSQL database. Please check the server and credentials.")