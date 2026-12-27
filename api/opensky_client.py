"""Клиент для работы с OpenSky Network API."""
import requests
from config import OPENSKY_URL, USER_AGENT


def get_aeroplanes_in_bbox(bbox_min_lat, bbox_max_lat, bbox_min_lon, bbox_max_lon):
    """
    Получает данные о самолётах в заданном прямоугольнике (bbox).
    Возвращает список состояний (states) или пустой список.
    """
    params = {
        "lamin": bbox_min_lat,
        "lamax": bbox_max_lat,
        "lomin": bbox_min_lon,
        "lomax": bbox_max_lon,
    }
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(OPENSKY_URL, params=params, headers=headers, timeout=20)
        response.raise_for_status()
        data = response.json()
        return data.get("states") or []
    except requests.RequestException as e:
        print(f"Ошибка OpenSky API: {e}")
        return []


def parse_state(state: list) -> dict:
    """
    Преобразует одну запись state из OpenSky в словарь.
    Формат state по документации OpenSky:
    0 icao24, 1 callsign, 2 origin_country, 3 time_position,
    4 last_contact, 5 longitude, 6 latitude, 7 baro_altitude,
    8 on_ground, 9 velocity, 10 true_track, 11 vertical_rate, ...
    """
    return {
        "icao24": state[0],
        "callsign": (state[1] or "").strip() or None,
        "longitude": state[5],
        "latitude": state[6],
        "altitude": state[7],
        "on_ground": state[8],
        "velocity": state[9],
    }
