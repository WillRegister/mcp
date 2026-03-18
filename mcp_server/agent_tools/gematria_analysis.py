import sqlite3
import string

class GematriaCalculator:
    PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101]
    def calculate_ordinal(self, text):
        text = text.upper()
        return sum(ord(char) - 64 for char in text if 'A' <= char <= 'Z')
    def calculate_reduction(self, text):
        text = text.upper()
        total = 0
        for char in text:
            if 'A' <= char <= 'Z':
                n = ord(char) - 64
                reduced = (n - 1) % 9 + 1
                total += reduced
        return total
    def calculate_primes(self, text):
        text = text.upper()
        total = 0
        for char in text:
            if 'A' <= char <= 'Z':
                idx = ord(char) - 65
                total += self.PRIMES[idx]
        return total

calc = GematriaCalculator()
phrases = [
    "Mohammed Nazeer Paktiawal", "Richardson Texas", "Dallas", "North Texas",
    "Olivia Wojciechowska", "Liverpool",
    "Abu Ali al-Askari", "Iraq",
    "Temora", "New South Wales",
    "Shoshana Strock", "Orit Strock", "Israel",
    "Sun 356", "Moon 328"
]

db_path = "/home/will/harbor/gematria.db"
conn = sqlite3.connect(db_path)

results_list = []

for p in phrases:
    ord_val = calc.calculate_ordinal(p)
    red_val = calc.calculate_reduction(p)
    pri_val = calc.calculate_primes(p)
    
    # Save to DB
    conn.execute('''
        INSERT INTO gematria_results (text, ordinal, reduction, primes)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(text) DO UPDATE SET
            ordinal=excluded.ordinal,
            reduction=excluded.reduction,
            primes=excluded.primes
    ''', (p, ord_val, red_val, pri_val))
    conn.commit()
    
    # Search for matches
    cursor = conn.execute("SELECT text FROM gematria_results WHERE (ordinal = ? OR reduction = ? OR primes = ?) AND text != ?", (ord_val, red_val, pri_val, p))
    matches = list(set([row[0] for row in cursor.fetchall()]))
    
    results_list.append({
        "phrase": p,
        "ordinal": ord_val,
        "reduction": red_val,
        "primes": pri_val,
        "matches": matches[:5]
    })

import json
print(json.dumps(results_list, indent=2))

conn.close()
