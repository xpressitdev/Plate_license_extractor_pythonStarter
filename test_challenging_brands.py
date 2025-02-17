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
        "This MERSEDES beats my old TOYOTA",  # Should detect Mercedes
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

def test_comprehensive_brand_cases():
    processor = CarWashDataProcessor()

    test_cases = [
        # Numeric suffixes
        "ToYoTa123 B1234ABC",  # Should detect Toyota
        "HONDA456 Jazz",       # Should detect Honda
        "BMW789 X5",          # Should detect BMW

        # Prefixed brands
        "Customer: TOYOTA Innova",
        "Car: HONDA Civic",
        "Vehicle: BMW 320i",
        "ID:12345 MERCEDES C200",

        # Multiple brands with noise
        "TOYOTA better than HONDA",
        "Customer chose MERCEDES over BMW",
        "Comparing HONDA and TOYOTA performance",

        # Mixed case with special characters
        "T.o.y.o.t.a Innova",
        "H-O-N-D-A Civic",
        "B*M*W X5",

        # Regional variations and common misspellings
        "toyoda avanza",     # Common misspelling
        "hunday accent",     # Should not detect as valid brand
        "mersedes c200",     # Should detect as Mercedes
        "bee-em-double-u",   # Should detect as BMW
    ]

    print("\nTesting comprehensive brand detection cases...\n")
    for test_input in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")
        print("-" * 50)

def test_model_detection():
    processor = CarWashDataProcessor()

    test_cases = [
        # Standard model names
        ("Toyota Innova B1234ABC", "toyota", "innova"),
        ("Honda Jazz BAK5678", "honda", "jazz"),
        ("BMW X5 B9012XYZ", "bmw", "x5"),

        # Models with numbers
        ("Mercedes C200 AMG B3456DEF", "mercedes", "c200"),
        ("BMW 320i Sport B7890GHI", "bmw", "320i"),
        ("BMW 530i M B1357JKL", "bmw", "530i"),

        # Models with special characters
        ("Nissan X-Trail B2468MNO", "nissan", "x-trail"),
        ("Honda HR-V B9876PQR", "honda", "hr-v"),
        ("BMW X-Drive B5432STU", "bmw", "x3"),

        # Models with variants
        ("Toyota Innova Reborn B8765VWX", "toyota", "innova reborn"),
        ("Honda Jazz RS BAK4321YZ", "honda", "jazz rs"),
        ("Toyota Avanza Veloz B9999AAA", "toyota", "avanza veloz"),

        # Complex cases
        ("Customer's MERCEDES-BENZ C200 2023 B1111BBB", "mercedes", "c200"),
        ("My BMW 320i M Sport BAK2222CCC", "bmw", "320i"),
        ("All New Toyota Innova B3333DDD", "toyota", "innova"),

        # Add Haval test cases
        ("Haval H6 GT Ultra BAP4455", "haval", "h6 gt ultra"),
        ("HAVAL H6 LUX B1234ABC", "haval", "h6 lux"),
        ("HVL H6 Premium BAK5678", "haval", "h6 premium"),
        ("Great Wall H6 Hybrid B9012XYZ", "haval", "h6 hybrid"),
        ("HAVAL JOLION Ultra B3456DEF", "haval", "jolion ultra"),
        ("Haval H2 B7890GHI", "haval", "h2"),
    ]

    print("\nTesting model detection cases...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_model_edge_cases():
    processor = CarWashDataProcessor()

    test_cases = [
        # Mixed alphanumeric with variants
        ("BMW 320i xDrive M Sport", "bmw", "320i"),
        ("Mercedes C300 4MATIC AMG", "mercedes", "c300"),
        ("BMW M340i xDrive", "bmw", "340i"),

        # Multiple number patterns
        ("BMW X5 3.0i M", "bmw", "x5"),
        ("Toyota Innova 2.4V", "toyota", "innova"),
        ("BMW X3 xDrive20i", "bmw", "x3"),

        # Special editions
        ("Honda Jazz RS CVT Special Edition", "honda", "jazz rs"),
        ("Toyota Fortuner VRZ 4x2", "toyota", "fortuner vrz"),
        ("Toyota Kijang Innova V 2.0", "toyota", "innova"),

        # Models with multiple hyphens
        ("Nissan X-Trail T32 2.5 X-Tremer", "nissan", "x-trail"),
        ("Honda HR-V 1.5L E-CVT", "honda", "hr-v"),
        ("Toyota All New Cross", "toyota", "cross"),

        # More complex variant combinations
        ("Mercedes-Benz C300 AMG Line 4MATIC", "mercedes", "c300"),
        ("BMW 530i M Sport xDrive", "bmw", "530i"),
        ("Toyota Fortuner 4x4 VRZ TRD", "toyota", "fortuner vrz"),

        # Additional challenging cases
        ("BMW 3-Series 330i xDrive", "bmw", "3-series"),
        ("Mercedes E200 Avantgarde Line", "mercedes", "e200"),
        ("BMW X5 M50i xDrive", "bmw", "x5"),
        ("Toyota Fortuner 2.8 VRZ 4x4 TRD Sportivo", "toyota", "fortuner vrz"),
        ("Honda Jazz 1.5 RS CVT Two-Tone", "honda", "jazz rs"),
        ("Nissan X-Trail 2.5L Hybrid e-POWER", "nissan", "x-trail"),

        # M-series and AMG variants
        ("BMW M3 Competition", "bmw", "m3"),
        ("BMW M4 xDrive", "bmw", "m4"),
        ("BMW M5 CS", "bmw", "m5"),
        ("Mercedes-AMG C63 S", "mercedes", "c63"),
        ("Mercedes-AMG E53 4MATIC+", "mercedes", "e53"),
        ("Mercedes-AMG GT 63 S", "mercedes", "gt"),
        ("Mercedes C63s AMG", "mercedes", "c63"),
        ("Mercedes-AMG C43 4MATIC+", "mercedes", "c43"),
        ("BMW M340i xDrive", "bmw", "340i"),
        ("BMW M440i Gran Coupe", "bmw", "4-series"),

        # Gran Coupe and special editions
        ("BMW 840i Gran Coupe", "bmw", "8-series"),
        ("BMW M850i xDrive Gran Coupe", "bmw", "8-series"),
        ("Mercedes-Benz CLS 450 4MATIC", "mercedes", "cls450"),
        ("BMW M4 Competition xDrive", "bmw", "m4"),
        ("Mercedes-AMG C 63 S E PERFORMANCE", "mercedes", "c63"),

        # Additional BMW M variants
        ("BMW M3 Competition xDrive", "bmw", "m3"),
        ("BMW M4 CSL", "bmw", "m4"),
        ("BMW M5 Competition", "bmw", "m5"),
        ("BMW M8 Gran Coupe Competition", "bmw", "8-series"),
        ("BMW M440i xDrive Gran Coupe", "bmw", "4-series"),

        # Additional Mercedes-AMG variants
        ("Mercedes-AMG GT 63 S E Performance", "mercedes", "gt"),
        ("Mercedes-AMG C 43 4MATIC", "mercedes", "c43"),
        ("Mercedes-AMG E 53 Coupe 4MATIC+", "mercedes", "e53"),
        ("Mercedes-AMG CLS 53 4MATIC+", "mercedes", "cls53"),
        ("Mercedes-AMG S 63 E Performance", "mercedes", "s63"),

        # M Performance and AMG edge cases
        ("BMW M340i xDrive", "bmw", "340i"),
        ("BMW M440i Gran Coupe", "bmw", "4-series"),
        ("Mercedes C63s AMG", "mercedes", "c63"),
        ("Mercedes-AMG C43 4MATIC+", "mercedes", "c43"),
        ("BMW M4 Competition xDrive", "bmw", "m4"),
        ("Mercedes-AMG C 63 S E PERFORMANCE", "mercedes", "c63")
    ]

    print("\nTesting model edge cases...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_haval_models():
    processor = CarWashDataProcessor()

    test_cases = [
        # Base H6 variants
        ("Haval H6 GT Ultra BAP4455", "haval", "h6 gt ultra"),
        ("HAVAL H6 LUX B1234ABC", "haval", "h6 lux"),
        ("HVL H6 Premium BAK5678", "haval", "h6 premium"),
        ("Great Wall H6 Hybrid B9012XYZ", "haval", "h6 hybrid"),

        # Jolion variants
        ("HAVAL JOLION Ultra B3456DEF", "haval", "jolion ultra"),
        ("Haval Jolion Lux B7890GHI", "haval", "jolion lux"),
        ("HVL Jolion S BAB1234", "haval", "jolion s"),

        # Other H-series models
        ("Haval H2 B4567ABC", "haval", "h2"),
        ("HAVAL H7 BCD8901", "haval", "h7"),
        ("Great Wall H9 DEF2345", "haval", "h9")
    ]

    print("\nTesting Haval model detection specifically...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_haval_jolion_cases():
    processor = CarWashDataProcessor()

    test_cases = [
        # Basic Jolion cases
        ("BH3 Haval Jolion", "haval", "jolion"),
        ("BH3 HAVAL JOLION ULTRA", "haval", "jolion ultra"),
        ("BH3 HVL Jolion Lux", "haval", "jolion lux"),
        ("BH3 Great Wall Jolion S", "haval", "jolion s"),

        # Edge cases with different formats
        ("Haval BH3 Jolion", "haval", "jolion"),
        ("HAVAL JOLION BH3", "haval", "jolion"),
        ("BH-3 Haval Jolion Ultra", "haval", "jolion ultra")
    ]

    print("\nTesting Haval Jolion detection specifically...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_toyota_model_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Fortuner variants with engine sizes and packages
        ("Toyota Fortuner VRZ 4x2 2.4 B1234ABC", "toyota", "fortuner vrz"),
        ("FORTUNER 2.8 VRZ 4x4 TRD Sportivo BAK5678", "toyota", "fortuner vrz"),
        ("Toyota Fortuner 2.4 G B9012XYZ", "toyota", "fortuner"),
        ("Fortuner TRD Sportivo Diesel B3456DEF", "toyota", "fortuner"),

        # Innova variants with engine sizes
        ("Kijang Innova Reborn 2.4 V B7890GHI", "toyota", "innova reborn"),
        ("ALL NEW INNOVA 2.0 G Diesel B1357JKL", "toyota", "innova"),
        ("Toyota Innova Venturer 2.4 Q B2468MNO", "toyota", "innova"),

        # Avanza variants with transmissions
        ("Great New Avanza Veloz 1.5 AT B9876PQR", "toyota", "avanza veloz"),
        ("ALL NEW AVANZA 1.3 G MT B5432STU", "toyota", "avanza"),
        ("Toyota Avanza 1.5 G CVT B8765VWX", "toyota", "avanza"),

        # Land Cruiser variants with engine types
        ("Toyota Land Cruiser Prado VX V6 B4321YZ", "toyota", "land cruiser prado"),
        ("LAND CRUISER 300 ZX V8 B1111BBB", "toyota", "land cruiser"),

        # Alphard/Vellfire variants with engine sizes
        ("Toyota Alphard 2.5 Hybrid Executive B2222CCC", "toyota", "alphard"),
        ("VELLFIRE 3.5 ZG B3333DDD", "toyota", "vellfire"),

        # Yaris variants with transmissions
        ("Toyota Yaris TRD Sportivo 1.5 CVT B4444EEE", "toyota", "yaris"),
        ("YARIS G CVT 1.5 B5555FFF", "toyota", "yaris"),

        # Camry variants with engine sizes
        ("Toyota Camry 2.5 V Hybrid B6666GGG", "toyota", "camry"),
        ("CAMRY 3.5 V6 Premium B7777HHH", "toyota", "camry"),

        # Corolla variants with transmissions
        ("Toyota Corolla Altis 1.8 Hybrid B8888III", "toyota", "altis"),
        ("COROLLA 1.6 G CVT B9999JJJ", "toyota", "corolla"),

        # Complex combinations
        ("All New Toyota Fortuner VRZ 2.4 4x2 TRD B1212KKK", "toyota", "fortuner vrz"),
        ("GREAT NEW AVANZA VELOZ 1.5 AT CVT B3434LLL", "toyota", "avanza veloz"),
        ("Kijang Innova Reborn Diesel 2.4 V Luxury B5656MMM", "toyota", "innova reborn")
    ]

    print("\nTesting Toyota model variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_toyota_model_variants()
    test_challenging_brand_cases()
    test_model_based_brand_inference()
    test_blank_inputs()
    test_mixed_content()
    test_comprehensive_brand_cases()
    test_model_detection()
    test_model_edge_cases()
    test_haval_models()
    test_haval_jolion_cases()