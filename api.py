from fastapi import FastAPI
from bikes import get_nearby_stations, get_weather, distance_km
from rules import recommend
app = FastAPI()

@app.get("/hello")
def hello(name: str):
    """Return a greeting for the given name."""
    return {"message": f"Hello {name}"}

@app.get("/stations/nearby")
def stations_nearby(lat: float, lon: float, limit: int = 5):
    """Return the closest stations that have bikes available."""
    return get_nearby_stations(lat, lon, limit)

def count_close(stations, item):
    """Add up the bikes or docks at stations within 0.5 km."""
    total = 0
    for station in stations:
        if station["distance_km"] <= 0.5:
            total = total + station[item]
    return total


@app.get("/trips/recommend")
def trips_recommend(start_lat: float, start_lon: float, end_lat: float, end_lon: float):
    """Recommend walk, bike or transit for a trip, with the numbers used to decide."""
    distance = distance_km(start_lat, start_lon, end_lat, end_lon)
    # Bikes are needed at the start, free docks at the end
    start_stations = get_nearby_stations(start_lat, start_lon)
    end_stations = get_nearby_stations(end_lat, end_lon, need="docks")
    weather = get_weather(start_lat, start_lon)

    bikes = count_close(start_stations, "bikes")
    docks = count_close(end_stations, "docks")
    rain = weather["precipitation"]
    temperature = weather["temperature_2m"]

    result = recommend(distance, bikes, docks, rain, temperature)
    # Add the trip details to the answer and reason
    result["distance_km"] = round(distance, 2)
    result["bikes_near_start"] = bikes
    result["docks_near_end"] = docks
    result["rain_mm"] = rain
    result["temperature_c"] = temperature
    return result