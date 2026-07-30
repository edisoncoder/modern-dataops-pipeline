import os
import time
import logging
import requests
import pandas as pd
from sqlalchemy import create_engine

# Structured logging configuration (Production Standard)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Now, if the environment variables are missing, the application will fail safely
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.environ["DB_NAME"]

# Coordinates of Valencia, Spain
LATITUDE = 39.4697
LONGITUDE = -0.3774

def fetch_weather_data():
    """Consumes real data from the public Open-Meteo API."""
    url = f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current_weather=true"
    logger.info("Initiating request to the Open-Meteo API...")
    response = requests.get(url)
    response.raise_for_status()
    return response.json()["current_weather"]

def transform_data(raw_data):
    """Processes and structures data using Pandas."""
    logger.info("Transforming raw data with Pandas...")
    df = pd.DataFrame([raw_data])
    
    # Renames and selects columns of interest
    df = df.rename(columns={
        "time": "timestamp",
        "temperature": "temperature_celsius",
        "windspeed": "wind_speed_kmh",
        "weathercode": "weather_code"
    })
    
    # Adds control metadata
    df["ingested_at"] = pd.Timestamp.now(tz="UTC")
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.tz_localize("UTC")
    
    return df[["timestamp", "temperature_celsius", "wind_speed_kmh", "weather_code", "ingested_at"]]

def load_to_postgres(df):
    """Inserts data incrementally into PostgreSQL."""
    connection_string = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    logger.info("Starting data load into PostgreSQL...")
    # `append` ensures incremental loading (conceptual Watermarking).
    df.to_sql("weather_metrics", con=engine, if_exists="append", index=False)
    logger.info("Data successfully entered!")

def main():
    try:
        raw = fetch_weather_data()
        processed_df = transform_data(raw)
        load_to_postgres(processed_df)
    except Exception as e:
        logger.error(f"Pipeline execution failure: {str(e)}")

if __name__ == "__main__":
    # Keeps the container alive by simulating a simple cron job every 10 minutes.
    while True:
        main()
        logger.info("Waiting 10 minutes for the next execution...")
        time.sleep(900)