from car_wash_processor import CarWashDataProcessor

def test_challenging_brand_cases():
    processor = CarWashDataProcessor()

    test_cases = [
        # Multiple brands in one string
        "TOYOTA vs HONDA drag race",  # Should detect first brand
        "MERCY beating BMW on track",  # Should detect first brand

        # Heavy misspellings and variants
        "Toyyta Avanza",  # Misspelled Toyota
        "Hounda Jazz",    # Misspelled Honda
        "Mersedes C200",  # Misspelled Mercedes
        "Daihatsuu",      # Misspelled Daihatsu

        # Mixed case and special characters
        "ToYoTa*InNoVa",
        "H.O.N.D.A civic",
        "B.M.W-320i",
        "MERC!!!BENZ",

        # Regional variations and slang
        "mbenz c200",
        "bee-em 320i",
        "merci c300",
        "dhaitsu xenia",

        # Brand names embedded in other words
        "MYTOYOTACAR",
        "THEHONDASTORE",
        "NEWBMWDEALER",

        # Complex combinations
        "B 1234 ABC TOYOTTA vs HUNDAY drag",  # Misspelled Toyota and Hyundai with plate
        "MARCEDES-BENS C200 vs BeeMW",        # Multiple misspelled brands
        "my TOYTA is better than MERSEDES",    # Multiple misspelled brands

        # Additional comparative cases
        "TOYTA better than HONDA CRV",         # Should detect Toyota
        "This MERSEDES beats my old TOYOTTA",  # Should detect Mercedes
        "New HONDA is faster than old BMW"     # Should detect Honda
    ]

    print("\nTesting challenging brand detection cases...\n")
    for test_input in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")
        print("-" * 50)

if __name__ == "__main__":
    test_challenging_brand_cases()