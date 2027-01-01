import sqlite3
from datetime import datetime

def create_table():
    """Create the station history table if it doesn't exist yet."""
    connection = sqlite3.connect("bikes.db")
    connection.execute("""
        CREATE TABLE IF NOT EXISTS station_history (
            station_id TEXT,
            bikes INTEGER,
            docks INTEGER,
            timestamp TEXT
        )
    """)
    connection.commit()
    connection.close()

def save_stations(stations):
    """Save the bike and dock counts for every station."""
    connection = sqlite3.connect("bikes.db")
    timestamp = datetime.now().isoformat(timespec="seconds")
    for station in stations:
        connection.execute(
            "INSERT INTO station_history VALUES (?, ?, ?, ?)",
            (station["station_id"], station["num_vehicles_available"], station["num_docks_available"], timestamp),
        )
    connection.commit()
    connection.close()
    print(f"Saved {len(stations)} stations")

def get_history(station_id):
    """Return the saved counts for one station, by newest first."""
    connection = sqlite3.connect("bikes.db")
    rows = connection.execute(
        "SELECT bikes, docks, timestamp FROM station_history WHERE station_id = ? ORDER BY timestamp DESC",
        (station_id,),
    ).fetchall()
    connection.close()
    return rows

if __name__ == "__main__":
    create_table()
    print("Table is ready")
    for row in get_history("7000"):
        print(row)