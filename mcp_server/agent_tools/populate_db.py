from gematria import GematriaCalculator, SQLiteStorage

def populate():
    calc = GematriaCalculator()
    storage = SQLiteStorage()
    
    words = [
        "President", "Washington", "Gold", "Silver", "Election", 
        "Freedom", "Justice", "Truth", "Agent", "Harness", 
        "Artificial Intelligence", "Blockchain", "Crypto", "Global",
        "Peace", "War", "Economy", "Federal Reserve", "Market"
    ]
    
    for word in words:
        res = calc.get_all(word)
        storage.save(res)
        print(f"Stored: {word} -> {res['ordinal']}, {res['reduction']}, {res['primes']}")

if __name__ == "__main__":
    populate()
