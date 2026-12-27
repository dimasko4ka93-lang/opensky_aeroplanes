"""Модуль создания схемы базы данных."""
from db.connection import get_connection


def create_tables():
    """Создаёт таблицы countries и aeroplanes, если они ещё не существуют."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS countries (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
            iso_code VARCHAR(2) NOT NULL UNIQUE,
            latitude DOUBLE PRECISION NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            bbox_min_lat DOUBLE PRECISION,
            bbox_max_lat DOUBLE PRECISION,
            bbox_min_lon DOUBLE PRECISION,
            bbox_max_lon DOUBLE PRECISION
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS aeroplanes (
            id SERIAL PRIMARY KEY,
            icao24 VARCHAR(10) NOT NULL UNIQUE,
            callsign VARCHAR(50),
            country_id INTEGER REFERENCES countries(id) ON DELETE CASCADE,
            velocity DOUBLE PRECISION,
            latitude DOUBLE PRECISION,
            longitude DOUBLE PRECISION,
            altitude DOUBLE PRECISION,
            on_ground BOOLEAN
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("Таблицы созданы (или уже существуют).")
