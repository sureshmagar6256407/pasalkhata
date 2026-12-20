import os
import pymssql
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

def get_db_connection():
    """
    Establishes and returns a connection to the Docker MSSQL 'pasalkhata' database.
    """
    server = os.getenv("DB_SERVER")
    port = os.getenv("DB_PORT", "1433")
    database = os.getenv("DB_NAME", "pasalkhata")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    # Validate that all required credentials exist in the .env file
    if not server or not database or not user or not password:
        raise ValueError("Missing required database credentials in the .env file.")

    try:
        conn = pymssql.connect(
            server=server,
            port=port,
            user=user,
            password=password,
            database=database  ,
            as_dict= True
        )
        return conn
    except pymssql.Error as e:
        print(f"Database Connection Error: {e}")
        raise Exception("Failed to connect to the MSSQL database. Please check the server and credentials.")

