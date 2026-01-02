from search_engine import SearchEngine
import os

def test_engine():
    if not os.path.exists("data_ta.xlsx"):
        print("Data file not found, skipping test.")
        return

    print("Loading Engine...")
    engine = SearchEngine('data_ta.xlsx')
    engine.load_data()
    print("Engine Loaded.")
    
    # Test 1: Basic Search
    query1 = "algoritma"
    print(f"\nTest Query: '{query1}'")
    results, _, _ = engine.search(query1)
    for r in results:
        print(f" - {r['judul']} (Score: {r['rank']:.4f})")
        
    # Test 2: Wildcard
    query2 = "algor*tma" # Should match algoritma
    print(f"\nTest Query: '{query2}'")
    results, _, expanded = engine.search(query2)
    print(f"Expanded tokens: {expanded}")
    for r in results:
        print(f" - {r['judul']} (Score: {r['rank']:.4f})")

    # Test 3: Spell check
    query3 = "sistem pakar" # Should match sistem
    # typo
    query3_typo = "sistim pakar"
    print(f"\nTest Query: '{query3_typo}'")
    results, suggestions, tokens = engine.search(query3_typo)
    print(f"Did you mean: {suggestions}")
    print(f"Tokens used: {tokens}")
    for r in results[:2]:
         print(f" - {r['judul']}")

if __name__ == "__main__":
    test_engine()
