"""Конфигурация проекта."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- База данных ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "opensky_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

# --- Страны для мониторинга (минимум 4, можно больше) ---
# Формат: (название для Nominatim, ISO-код страны для OpenSky)
COUNTRIES = [
    ("Russia", "RU"),
    ("United States", "US"),
    ("Germany", "DE"),
    ("France", "FR"),
    ("United Kingdom", "GB"),
    ("Italy", "IT"),
    ("Spain", "ES"),
    ("Canada", "CA"),
    ("China", "CN"),
    ("Japan", "JP"),
]
# --- API ---
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENSKY_URL = "https://opensky-network.org/api/states/all"

# User-Agent обязателен для Nominatim (иначе блокируют)
USER_AGENT = "opensky_aeroplanes_coursework/1.0 (student@example.com)"
