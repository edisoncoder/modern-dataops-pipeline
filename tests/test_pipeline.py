import pytest
import pandas as pd
from app.pipeline import transform_data

def test_transform_data_success():
    """
    Test case to verify that the raw JSON payload from the Open-Meteo API
    is correctly transformed into a structured Pandas DataFrame.
    """
    # Mocking a realistic raw payload from the weather API
    mock_raw_data = {
        "time": "2026-07-28T12:00",
        "temperature": 25.5,
        "windspeed": 12.3,
        "weathercode": 1
    }
    
    # Execute the transformation logic
    df = transform_data(mock_raw_data)
    
    # Assertions to guarantee data schema and integrity
    assert isinstance(df, pd.DataFrame), "Output must be a Pandas DataFrame"
    assert len(df) == 1, "DataFrame should contain exactly 1 row of data"
    assert "temperature_celsius" in df.columns, "Missing temperature column"
    assert "wind_speed_kmh" in df.columns, "Missing wind speed column"
    assert "weather_code" in df.columns, "Missing weather code column"
    assert "ingested_at" in df.columns, "Missing metadata ingestion timestamp"
    
    # Verify value mapping accuracy
    assert df.loc[0, "temperature_celsius"] == 25.5
    assert df.loc[0, "wind_speed_kmh"] == 12.3
    assert df.loc[0, "weather_code"] == 1