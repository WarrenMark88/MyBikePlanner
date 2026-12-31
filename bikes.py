import requests
import math

def get_json(url):
    """Requesting a URL and return its JSON."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()
# Start from the main GBFS page, listing every feed the Bike Share publishes
url = "https://toronto.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json"
data=get_json(url)
feeds=data["data"]["feeds"]

for feed in feeds:
    print(feed["name"])

# Live bike counts. This feed only has station IDs, no names
status_url="https://toronto.publicbikesystem.net/customer/gbfs/v3.0/station_status"
status_data=get_json(status_url)
stations=status_data["data"]["stations"]

for station in stations[:5]:
    print(station["station_id"],station["num_vehicles_available"])

# Store counts by station ID
stationID_to_availability = {}
for station in stations:
    stationID_to_availability[station["station_id"]] = station["num_vehicles_available"]


# Joining station names and availability on station_id
info_url = "https://toronto.publicbikesystem.net/customer/gbfs/v3.0/station_information"
info_data = get_json(info_url)
info_stations = info_data["data"]["stations"]

for station in info_stations[:5]:
    name = station["name"][0]["text"]
    print(name, stationID_to_availability[station["station_id"]])

def distance_km(lat1, lon1, lat2, lon2):
    """Return the straight-line distance between two points in km."""
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))

# Union Station
my_lat = 43.6453
my_lon = -79.3806

nearby = []
for station in info_stations:
    bikes = stationID_to_availability[station["station_id"]]
    if bikes > 0:
        distance = distance_km(my_lat, my_lon, station["lat"], station["lon"])
        nearby.append((distance, station["name"][0]["text"], bikes))

nearby.sort()

for distance, name, bikes in nearby[:5]:
    print(f"{name}: {bikes} bikes, {distance:.2f} km away")

# Determining weather for viability 
def get_weather(lat, lon):
    """Return the current weather at a given location using latitude and longitude."""
    weather_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,precipitation,wind_speed_10m"
    )
    return get_json(weather_url)["current"]


# Weather helps decide whether biking is a good option
current = get_weather(my_lat, my_lon)
temperature = current["temperature_2m"]
rain = current["precipitation"]
wind = current["wind_speed_10m"]

print(f"{temperature}°C, {rain} mm precipitation, wind {wind} km/h")