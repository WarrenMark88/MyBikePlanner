import requests
import math
from database import save_stations
import time

def get_json(url):
    """Requesting a URL and return its JSON."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()



def distance_km(lat1, lon1, lat2, lon2):
    """Return the straight-line distance between two points in km."""
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    # Haversine formula. 6371 is the Earth's radius in km
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))

def get_distance(station):
    """Return a station's distance, used for sorting."""
    return station["distance_km"]

# Remembers the last download and when it happened
cache = {"stations": None, "info": None, "time": 0}

def get_live_stations():
    """Return live bike counts, reusing them if they're under a minute old."""
    age = time.time() - cache["time"]
    if age < 60:
        print("Using saved data")
        return cache["stations"]

    print("Fetching new data")
    status_url = "https://toronto.publicbikesystem.net/customer/gbfs/v3.0/station_status"
    info_url = "https://toronto.publicbikesystem.net/customer/gbfs/v3.0/station_information"
    try:
        stations = get_json(status_url)["data"]["stations"]
        info = get_json(info_url)["data"]["stations"]
    except requests.RequestException:
        if cache["stations"] is None:
            raise
        print("Bike service is down, using old data")
        return cache["stations"]

    save_stations(stations)
    cache["stations"] = stations
    cache["info"] = info
    cache["time"] = time.time()
    return stations

def get_nearby_stations(lat, lon, limit=5, need="bikes"):
    """Return the closest stations that have bikes or docks available."""
    stations = get_live_stations()

    # Store counts by station ID
    stationID_to_availability = {}
    stationID_to_docks = {}
    for station in stations:
        stationID_to_availability[station["station_id"]] = station["num_vehicles_available"]
        stationID_to_docks[station["station_id"]] = station["num_docks_available"]
   
    info_stations = cache["info"]
    
    nearby = []
    for station in info_stations:
        bikes = stationID_to_availability[station["station_id"]]
        docks = stationID_to_docks[station["station_id"]]
        counts = {"bikes": bikes, "docks": docks}
        # Skip stations with none of what we need
        if counts[need] > 0:
            distance = distance_km(lat, lon, station["lat"], station["lon"])
            nearby.append({
                "name": station["name"][0]["text"],
                "bikes": bikes,
                "docks": docks,
                "distance_km": round(distance, 3),
            })
    # Closest stations first
    nearby.sort(key=get_distance)
    return nearby[:limit]


# Determining weather for viability 
def get_weather(lat, lon):
    """Return the current weather at a given location using latitude and longitude."""
    weather_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,precipitation,wind_speed_10m"
    )
    return get_json(weather_url)["current"]

if __name__ == "__main__":
    # Union Station
    my_lat = 43.6453
    my_lon = -79.3806

    for station in get_nearby_stations(my_lat, my_lon):
        print(f"{station['name']}: {station['bikes']} bikes, {station['distance_km']} km away")

    # Weather helps decide whether biking is a good option
    current = get_weather(my_lat, my_lon)
    temperature = current["temperature_2m"]
    rain = current["precipitation"]
    wind = current["wind_speed_10m"]

    print(f"{temperature}°C, {rain} mm precipitation, wind {wind} km/h")