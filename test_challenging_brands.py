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

def test_model_based_brand_inference():
    processor = CarWashDataProcessor()

    test_cases = [
        # Model names without explicit brand mention
        "Avanza BAB2212",           # Should detect Toyota
        "Innova Reborn B1234CD",    # Should detect Toyota
        "Jazz RS BK4567",           # Should detect Honda
        "C200 AMG B9012EF",         # Should detect Mercedes
        "320i M Sport BAK8901",     # Should detect BMW
        "Xenia Silver B5678GH"      # Should detect Daihatsu
    ]

    print("\nTesting brand inference from model names...\n")
    for test_input in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")
        print("-" * 50)

def test_blank_inputs():
    processor = CarWashDataProcessor()

    test_cases = [
        "",                 # Empty string
        None,              # None value
        "   ",             # Only whitespace
        "123",             # Numbers only
        "###",             # Special characters only
        ".",               # Single punctuation
        "\n\t",           # Only newlines and tabs
        "B1234",          # License plate only
        "1234ABC",        # Invalid plate format
        "2025",           # Year only
        "@#$%",           # Special chars only
        "🚗",             # Emoji only
        "汽车",           # Non-Latin characters
        "     \n\r\t   ", # Mixed whitespace
    ]

    print("\nTesting blank inputs handling...\n")
    for test_input in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        plate = processor.extract_license_plate(test_input)
        print(f"Input: '{test_input}'")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")
        print(f"Extracted Plate: {plate}")
        print("-" * 50)

def test_mixed_content():
    processor = CarWashDataProcessor()

    test_cases = [
        # Mixed alphanumeric with valid content
        "B1234ABC TOYOTA",           # License plate with brand
        "HONDA123 JAZZ",             # Brand with numbers
        "C200ABC MERCEDES",          # Model with letters

        # Multiple license plates
        "B1234ABC KG5678 TOYOTA",    # Should extract first valid plate
        "BAK1234 B5678CD HONDA",     # Multiple valid plates

        # Special formatting
        "T.O.Y.O.T.A B-1234-ABC",    # Dots and dashes
        "H-O-N-D-A BAK.1234.XY",     # Mixed separators

        # Mixed case with numbers
        "ToYoTa123 B1234ABC",
        "HoNdA456 BAK5678",

        # Valid content with noise
        "Customer: TOYOTA B1234ABC",
        "Car: HONDA, Plate: BAK5678",
        "ID:12345 BMW B1111CDE"
    ]

    print("\nTesting mixed content handling...\n")
    for test_input in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        plate = processor.extract_license_plate(test_input)
        print(f"Input: '{test_input}'")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")
        print(f"Extracted Plate: {plate}")
        print("-" * 50)

if __name__ == "__main__":
    test_challenging_brand_cases()
    test_model_based_brand_inference()
    test_blank_inputs()
    test_mixed_content()