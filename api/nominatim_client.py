"""Клиент для работы с Nominatim API (OpenStreetMap)."""
import time
import requests
from config import NOMINATIM_URL, USER_AGENT


def get_country_coordinates(country_name: str) -> dict | None:
    """
    Получает координаты и bounding box страны через Nominatim API.
    Возвращает словарь с полями lat, lon, bbox или None при ошибке.
    """
    params = {
        "q": country_name,
        "format": "json",
        "limit": 1
    }
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
        if not data:
            return None

        item = data[0]
        bbox = item.get("boundingbox", [None, None, None, None])
        return {
            "name": country_name,
            "lat": float(item["lat"]),
            "lon": float(item["lon"]),
            "bbox_min_lat": float(bbox[0]) if bbox[0] else None,
            "bbox_max_lat": float(bbox[1]) if bbox[1] else None,
            "bbox_min_lon": float(bbox[2]) if bbox[2] else None,
            "bbox_max_lon": float(bbox[3]) if bbox[3] else None,
        }
    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"Ошибка при получении координат для {country_name}: {e}")
        return None


def get_all_countries_coordinates(countries: list[tuple[str, str]]) -> list[dict]:
    """
    Получает координаты для списка стран.
    countries: список кортежей (название, iso_code).
    Делает паузу 1 секунду между запросами согласно правилам Nominatim.
    """
    results = []
    for name, iso_code in countries:
        coords = get_country_coordinates(name)
        if coords:
            coords["iso_code"] = iso_code
            results.append(coords)
        time.sleep(1.1)  # Nominatim требует не чаще 1 запроса в секунду
    return results
