import requests
from fastapi.testclient import TestClient
import api

client = TestClient(api.app)
TRIP = "/trips/recommend?start_lat=43.6453&start_lon=-79.3806&end_lat=43.6629&end_lon=-79.3957"


def fake_stations(lat, lon, limit=5, need="bikes"):
    """Pretend there is one station close by."""
    return [{"name": "Test", "bikes": 5, "docks": 5, "distance_km": 0.1}]


def broken_weather(lat, lon):
    """Pretend the weather service is down."""
    raise requests.ConnectionError


def test_no_key_is_blocked():
    response = client.get(TRIP)
    assert response.status_code == 401


def test_still_answers_when_weather_is_down(monkeypatch):
    monkeypatch.setattr(api, "get_nearby_stations", fake_stations)
    monkeypatch.setattr(api, "get_weather", broken_weather)
    response = client.get(TRIP, headers={"X-API-Key": api.API_KEY})
    assert response.status_code == 200
    assert response.json()["rain_mm"] is None