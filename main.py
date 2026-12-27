"""Точка входа: получение данных и загрузка в БД."""
from config import COUNTRIES
from db.connection import get_connection
from db.schema import create_tables
from api.nominatim_client import get_all_countries_coordinates
from api.opensky_client import get_aeroplanes_in_bbox, parse_state


def load_countries(cur, countries_data):
    """Загружает страны в таблицу countries и возвращает словарь iso_code -> id."""
    iso_to_id = {}
    for c in countries_data:
        cur.execute("""
            INSERT INTO countries (name, iso_code, latitude, longitude,
                                   bbox_min_lat, bbox_max_lat, bbox_min_lon, bbox_max_lon)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (iso_code) DO UPDATE SET
                name = EXCLUDED.name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                bbox_min_lat = EXCLUDED.bbox_min_lat,
                bbox_max_lat = EXCLUDED.bbox_max_lat,
                bbox_min_lon = EXCLUDED.bbox_min_lon,
                bbox_max_lon = EXCLUDED.bbox_max_lon
            RETURNING id;
        """, (
            c["name"], c["iso_code"], c["lat"], c["lon"],
            c["bbox_min_lat"], c["bbox_max_lat"],
            c["bbox_min_lon"], c["bbox_max_lon"]
        ))
        iso_to_id[c["iso_code"]] = cur.fetchone()[0]
    return iso_to_id


def load_aeroplanes(cur, iso_to_id, countries_data):
    """Загружает самолёты для каждой страны."""
    for c in countries_data:
        country_id = iso_to_id[c["iso_code"]]
        states = get_aeroplanes_in_bbox(
            c["bbox_min_lat"], c["bbox_max_lat"],
            c["bbox_min_lon"], c["bbox_max_lon"]
        )
        print(f"{c['name']}: найдено {len(states)} самолётов")
        for state in states:
            plane = parse_state(state)
            if not plane["icao24"]:
                continue
            cur.execute("""
                INSERT INTO aeroplanes (icao24, callsign, country_id, velocity,
                                        latitude, longitude, altitude, on_ground)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (icao24) DO UPDATE SET
                    callsign = EXCLUDED.callsign,
                    country_id = EXCLUDED.country_id,
                    velocity = EXCLUDED.velocity,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude,
                    altitude = EXCLUDED.altitude,
                    on_ground = EXCLUDED.on_ground;
            """, (
                plane["icao24"], plane["callsign"], country_id,
                plane["velocity"], plane["latitude"], plane["longitude"],
                plane["altitude"], plane["on_ground"]
            ))


def main():
    create_tables()
    conn = get_connection()
    cur = conn.cursor()

    print("Используем локальные координаты стран (Nominatim временно недоступен)...")
    countries_data = [
        {"name": "Russia", "iso_code": "RU", "lat": 60.0, "lon": 100.0,
         "bbox_min_lat": 41.0, "bbox_max_lat": 82.0, "bbox_min_lon": 19.0, "bbox_max_lon": 180.0},
        {"name": "United States", "iso_code": "US", "lat": 39.0, "lon": -98.0,
         "bbox_min_lat": 24.0, "bbox_max_lat": 49.0, "bbox_min_lon": -125.0, "bbox_max_lon": -66.0},
        {"name": "Germany", "iso_code": "DE", "lat": 51.0, "lon": 10.0,
         "bbox_min_lat": 47.0, "bbox_max_lat": 55.0, "bbox_min_lon": 5.0, "bbox_max_lon": 15.0},
        {"name": "France", "iso_code": "FR", "lat": 46.0, "lon": 2.0,
         "bbox_min_lat": 41.0, "bbox_max_lat": 51.0, "bbox_min_lon": -5.0, "bbox_max_lon": 10.0},
        {"name": "United Kingdom", "iso_code": "GB", "lat": 54.0, "lon": -2.0,
         "bbox_min_lat": 49.0, "bbox_max_lat": 61.0, "bbox_min_lon": -8.0, "bbox_max_lon": 2.0},
        {"name": "Italy", "iso_code": "IT", "lat": 42.8, "lon": 12.8,
         "bbox_min_lat": 36.6, "bbox_max_lat": 47.1, "bbox_min_lon": 6.6, "bbox_max_lon": 18.5},
        {"name": "Spain", "iso_code": "ES", "lat": 40.4, "lon": -3.7,
         "bbox_min_lat": 36.0, "bbox_max_lat": 43.8, "bbox_min_lon": -9.3, "bbox_max_lon": 4.3},
        {"name": "Canada", "iso_code": "CA", "lat": 56.1, "lon": -106.3,
         "bbox_min_lat": 41.7, "bbox_max_lat": 83.1, "bbox_min_lon": -141.0, "bbox_max_lon": -52.6},
        {"name": "China", "iso_code": "CN", "lat": 35.9, "lon": 104.2,
         "bbox_min_lat": 18.2, "bbox_max_lat": 53.6, "bbox_min_lon": 73.5, "bbox_max_lon": 134.8},
        {"name": "Japan", "iso_code": "JP", "lat": 36.2, "lon": 138.3,
         "bbox_min_lat": 24.0, "bbox_max_lat": 45.5, "bbox_min_lon": 122.9, "bbox_max_lon": 146.0},
    ]
    print(f"Получено стран: {len(countries_data)}")

    iso_to_id = load_countries(cur, countries_data)
    load_aeroplanes(cur, iso_to_id, countries_data)

    conn.commit()
    cur.close()
    conn.close()
    print("Данные загружены в БД.")


if __name__ == "__main__":
    main()
