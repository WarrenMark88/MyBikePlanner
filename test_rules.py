from rules import recommend


def test_short_trip_is_walk():
    result = recommend(0.5, 10, 10, 0, 15)
    assert result["answer"] == "walk"

def test_no_bikes_is_transit():
    result = recommend(2, 0, 10, 0, 15)
    assert result["answer"] == "transit"


def test_heavy_rain_is_transit():
    result = recommend(2, 10, 10, 5, 15)
    assert result["answer"] == "transit"


def test_long_trip_is_transit():
    result = recommend(8, 10, 10, 0, 15)
    assert result["answer"] == "transit"


def test_freezing_is_transit():
    result = recommend(2, 10, 10, 0, -10)
    assert result["answer"] == "transit"


def test_no_docks_is_transit():
    result = recommend(2, 10, 0, 0, 15)
    assert result["answer"] == "transit"


def test_good_trip_is_bike():
    result = recommend(2, 10, 10, 0, 15)
    assert result["answer"] == "bike"


def test_missing_weather_still_answers():
    result = recommend(2, 10, 10, None, None)
    assert result["answer"] == "bike"
    assert "unavailable" in result["reason"]