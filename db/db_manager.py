"""Класс DBManager для работы с данными в БД PostgreSQL."""
import psycopg2
from psycopg2.extras import DictCursor
from db.connection import get_connection


class DBManager:
    """Класс для выполнения запросов к базе данных."""

    def __init__(self):
        """Инициализация менеджера БД."""
        self.conn = get_connection()
        self.cur = self.conn.cursor(cursor_factory=DictCursor)

    def get_countries_and_aeroplanes_count(self):
        """
        Получает список всех стран и количество самолётов в их воздушных пространствах.
        Возвращает список кортежей (название страны, количество самолётов).
        """
        self.cur.execute("""
            SELECT c.name, COUNT(a.id) AS aeroplanes_count
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.id
            GROUP BY c.id, c.name
            ORDER BY aeroplanes_count DESC;
        """)
        return self.cur.fetchall()

    def get_all_aeroplanes(self):
        """
        Получает список всех воздушных судов.
        Возвращает список словарей с полной информацией о самолётах.
        """
        self.cur.execute("""
            SELECT a.id, a.icao24, a.callsign, c.name AS country,
                   a.velocity, a.latitude, a.longitude, a.altitude, a.on_ground
            FROM aeroplanes a
            LEFT JOIN countries c ON a.country_id = c.id
            ORDER BY a.id;
        """)
        return self.cur.fetchall()

    def get_avg_speed(self):
        """
        Получает среднюю скорость по всем самолётам.
        Возвращает одно число (float) или None, если самолётов нет.
        """
        self.cur.execute("""
            SELECT AVG(velocity) AS avg_speed
            FROM aeroplanes
            WHERE velocity IS NOT NULL;
        """)
        row = self.cur.fetchone()
        return row["avg_speed"] if row else None

    def get_aeroplanes_with_higher_speed(self):
        """
        Получает список всех самолётов, у которых скорость выше средней.
        Возвращает список словарей с информацией о самолётах.
        """
        self.cur.execute("""
            SELECT a.id, a.icao24, a.callsign, c.name AS country,
                   a.velocity, a.latitude, a.longitude, a.altitude, a.on_ground
            FROM aeroplanes a
            LEFT JOIN countries c ON a.country_id = c.id
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL)
            ORDER BY a.velocity DESC;
        """)
        return self.cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str):
        """
        Получает список всех самолётов, в позывном которых содержатся переданные символы.
        :param keyword: подстрока для поиска в callsign (например, 'ACA')
        Возвращает список словарей с информацией о самолётах.
        """
        self.cur.execute("""
            SELECT a.id, a.icao24, a.callsign, c.name AS country,
                   a.velocity, a.latitude, a.longitude, a.altitude, a.on_ground
            FROM aeroplanes a
            LEFT JOIN countries c ON a.country_id = c.id
            WHERE a.callsign ILIKE %s
            ORDER BY a.callsign;
        """, (f"%{keyword}%",))
        return self.cur.fetchall()

    def close(self):
        """Закрывает курсор и соединение с БД."""
        self.cur.close()
        self.conn.close()
