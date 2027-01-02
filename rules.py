def recommend(distance_km, bikes, docks, rain_mm, temp_c):
    """Pick walk, bike or transit, and say why."""
    # Rules run in order, so the first match wins
    # Distance is a straight line, so the real trip is longer
    if distance_km < 1:
        return {"answer": "walk", "reason": "It's a short trip."}
    if distance_km > 5:
        return {"answer": "transit", "reason": "It's too far to bike."}
    # Rain is the total for the last 15 minutes
    if rain_mm is not None and rain_mm > 0.6:
        return {"answer": "transit", "reason": "It's raining too much."}
    if temp_c is not None and temp_c < -5:
        return {"answer": "transit", "reason": "It's too cold to bike."}
    if bikes == 0:
        return {"answer": "transit", "reason": "There are no bikes near you."}
    if docks == 0:
        return {"answer": "transit", "reason": "There are no free docks near the end."}
    if rain_mm is None:
        return {"answer": "bike", "reason": "Good distance, but the weather is unavailable."}
    
    # Returns biking as an option if none of the above conditions were flagged
    return {"answer": "bike", "reason": "Good distance and weather."}