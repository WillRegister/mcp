import sqlite3
import os
import redis
from typing import Dict, Any, Optional


DEFAULT_SQLITE_PATH = os.getenv("GEMATRIA_DB_PATH", "/home/will/data/gematria/gematria.db")

class GematriaCalculator:
    # Primes corresponding to A=2, B=3, C=5 ... Z=101
    PRIMES = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 
        43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101
    ]

    @staticmethod
    def calculate_ordinal(text: str) -> int:
        text = text.upper()
        return sum(ord(char) - 64 for char in text if 'A' <= char <= 'Z')

    @staticmethod
    def calculate_reduction(text: str) -> int:
        text = text.upper()
        total = 0
        for char in text:
            if 'A' <= char <= 'Z':
                n = ord(char) - 64
                reduced = (n - 1) % 9 + 1
                total += reduced
        return total

    @staticmethod
    def calculate_reverse_ordinal(text: str) -> int:
        text = text.upper()
        return sum(27 - (ord(char) - 64) for char in text if 'A' <= char <= 'Z')

    @staticmethod
    def calculate_reverse_reduction(text: str) -> int:
        text = text.upper()
        total = 0
        for char in text:
            if 'A' <= char <= 'Z':
                reverse_n = 27 - (ord(char) - 64)
                reduced = (reverse_n - 1) % 9 + 1
                total += reduced
        return total

    def calculate_primes(self, text: str) -> int:
        text = text.upper()
        total = 0
        for char in text:
            if 'A' <= char <= 'Z':
                idx = ord(char) - 65
                total += self.PRIMES[idx]
        return total

    def get_all(self, text: str) -> Dict[str, Any]:
        return {
            "text": text,
            "ordinal": self.calculate_ordinal(text),
            "reduction": self.calculate_reduction(text),
            "reverse_ordinal": self.calculate_reverse_ordinal(text),
            "reverse_reduction": self.calculate_reverse_reduction(text),
            "primes": self.calculate_primes(text)
        }

class GematriaStorage:
    def save(self, data: Dict[str, Any]):
        raise NotImplementedError
    def get(self, text: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError
    def search_by_value(self, cipher: str, value: int) -> list:
        raise NotImplementedError

class RedisStorage(GematriaStorage):
    def __init__(self, host='redis', port=6379, db=0):
        self.r = redis.Redis(host=host, port=port, db=db, decode_responses=True)

    def save(self, data: Dict[str, Any]):
        text = data['text']
        self.r.hset(f"gematria:word:{text}", mapping=data)
        for cipher in ['ordinal', 'reduction', 'reverse_ordinal', 'reverse_reduction', 'primes']:
            val = data[cipher]
            self.r.sadd(f"gematria:index:{cipher}:{val}", text)

    def get(self, text: str) -> Optional[Dict[str, Any]]:
        data = self.r.hgetall(f"gematria:word:{text}")
        if not data: return None
        for k in ['ordinal', 'reduction', 'reverse_ordinal', 'reverse_reduction', 'primes']:
            data[k] = int(data[k])
        return data

    def search_by_value(self, cipher: str, value: int) -> list:
        return list(self.r.smembers(f"gematria:index:{cipher}:{value}"))

class SQLiteStorage(GematriaStorage):
    def __init__(self, db_path: str = DEFAULT_SQLITE_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS gematria_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT UNIQUE,
                    ordinal INTEGER,
                    reduction INTEGER,
                    reverse_ordinal INTEGER,
                    reverse_reduction INTEGER,
                    primes INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            columns = {row[1] for row in conn.execute("PRAGMA table_info(gematria_results)")}
            if "reverse_ordinal" not in columns:
                conn.execute("ALTER TABLE gematria_results ADD COLUMN reverse_ordinal INTEGER")
            if "reverse_reduction" not in columns:
                conn.execute("ALTER TABLE gematria_results ADD COLUMN reverse_reduction INTEGER")

    def save(self, data: Dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT INTO gematria_results (text, ordinal, reduction, reverse_ordinal, reverse_reduction, primes)
                VALUES (:text, :ordinal, :reduction, :reverse_ordinal, :reverse_reduction, :primes)
                ON CONFLICT(text) DO UPDATE SET
                    ordinal=excluded.ordinal,
                    reduction=excluded.reduction,
                    reverse_ordinal=excluded.reverse_ordinal,
                    reverse_reduction=excluded.reverse_reduction,
                    primes=excluded.primes
            ''', data)

    def get(self, text: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                'SELECT text, ordinal, reduction, reverse_ordinal, reverse_reduction, primes FROM gematria_results WHERE text = ?',
                (text,)
            )
            row = cursor.fetchone()
            if row:
                return {
                    "text": row[0],
                    "ordinal": row[1],
                    "reduction": row[2],
                    "reverse_ordinal": row[3],
                    "reverse_reduction": row[4],
                    "primes": row[5],
                }
            return None

    def search_by_value(self, cipher: str, value: int) -> list:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(f'SELECT text FROM gematria_results WHERE {cipher} = ?', (value,))
            return [row[0] for row in cursor.fetchall()]

def get_storage_engine() -> GematriaStorage:
    if os.getenv("USE_REDIS", "false").lower() == "true":
        return RedisStorage(host=os.getenv("REDIS_HOST", "redis"))
    return SQLiteStorage(db_path=DEFAULT_SQLITE_PATH)
