import os
import requests
import time
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader
from bikes import get_nearby_stations, get_weather, distance_km, cache
from rules import recommend
from database import create_table

app = FastAPI()
create_table()

load_dotenv()# Loads into os environment
API_KEY = os.environ["API_KEY"] #Grabs key from os environment
key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def check_key(key: str = Depends(key_header)):
    """Stop the request if the key is missing or wrong."""
    if key != API_KEY:
        raise HTTPException(status_code=401, detail="Missing or wrong API key")

@app.get("/hello")
def hello(name: str):
    """Return a greeting for the given name."""
    return {"message": f"Hello {name}"}

@app.get("/stations/nearby", dependencies=[Depends(check_key)])
def stations_nearby(lat: float, lon: float, limit: int = 5):
    """Return the closest stations that have bikes available."""
    try:
        return get_nearby_stations(lat, lon, limit)
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Bike service is unavailable")

def count_close(stations, item):
    """Add up the bikes or docks at stations within 0.5 km."""
    total = 0
    for station in stations:
        if station["distance_km"] <= 0.5:
            total = total + station[item]
    return total


@app.get("/trips/recommend", dependencies=[Depends(check_key)])
def trips_recommend(start_lat: float, start_lon: float, end_lat: float, end_lon: float):
    """Recommend walk, bike or transit for a trip, with the numbers used to decide."""
    distance = distance_km(start_lat, start_lon, end_lat, end_lon)
    # Bikes are needed at the start, free docks at the end
    try:
        start_stations = get_nearby_stations(start_lat, start_lon)
        end_stations = get_nearby_stations(end_lat, end_lon, need="docks")
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Bike service is unavailable")
    
    try:
        weather = get_weather(start_lat, start_lon)
        rain = weather["precipitation"]
        temperature = weather["temperature_2m"]
    except requests.RequestException:
        rain = None
        temperature = None

    bikes = count_close(start_stations, "bikes")
    docks = count_close(end_stations, "docks")

    result = recommend(distance, bikes, docks, rain, temperature)
    # Add the trip details to the answer and reason
    result["distance_km"] = round(distance, 2)
    result["bikes_near_start"] = bikes
    result["docks_near_end"] = docks
    result["rain_mm"] = rain
    result["temperature_c"] = temperature
    result["bike_data_age_seconds"] = round(time.time() - cache["time"])
    return result