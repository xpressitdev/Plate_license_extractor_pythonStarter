from car_wash_processor import CarWashDataProcessor
import logging

logging.basicConfig(level=logging.INFO)

def test_mercedes_comprehensive():
    processor = CarWashDataProcessor()

    test_cases = [
        # Mercedes-AMG variants
        ("Mercedes-AMG C 43 4MATIC+ B1234XY", "mercedes", "c43"),
        ("Mercedes-AMG E 53 Coupe 4MATIC+ BAK5678", "mercedes", "e53"),
        ("Mercedes-AMG GT 63 S E PERFORMANCE B9012CD", "mercedes", "gt63"),
        ("Mercedes C63s AMG 4MATIC+ B3456EF", "mercedes", "c63"),
        ("MERC C300 AMG Line B7890GH", "mercedes", "c300"),
        ("Mercedes-AMG CLS 53 4MATIC+ BAK1234", "mercedes", "cls53"),
        ("MB AMG E63 S 4MATIC+ B5678IJ", "mercedes", "e63"),
        ("Mercedes-Benz S580e AMG Line B9012KL", "mercedes", "s580"),

        # Mercedes with special formatting
        ("M-B.E.N.Z C200 AVANTGARDE B3456MN", "mercedes", "c200"),
        ("MERCY C300e 4MATIC EQ POWER BAK7890", "mercedes", "c300"),
        ("M.BENZ GLC300 4MATIC B1234OP", "mercedes", "glc300"),

        # BMW M Performance
        ("BMW M340i xDrive B5678QR", "bmw", "340i"),
        ("BMW M440i Gran Coupe BAK9012", "bmw", "4-series"),
        ("BMW M760Li xDrive B3456ST", "bmw", "760i"),
        ("BMW M850i xDrive Gran Coupe B7890UV", "bmw", "8-series"),

        # BMW M models
        ("BMW M3 Competition xDrive BAK1234", "bmw", "m3"),
        ("BMW M4 CSL B5678WX", "bmw", "m4"),
        ("BMW M5 CS B9012YZ", "bmw", "m5"),
        ("BMW M8 Gran Coupe Competition BAK3456", "bmw", "8-series"),

        # BMW with special formatting
        ("B.M.W 530i M Sport B7890AB", "bmw", "530i"),
        ("BeeMW X5 M50i xDrive B1234CD", "bmw", "x5"),
        ("BEE-EM X7 M60i BAK5678", "bmw", "x7"),

        # Complex combinations
        ("Mercedes-AMG C 63 S E PERFORMANCE vs BMW M3 Competition", "mercedes", "c63"),
        ("BMW M4 CSL racing against Mercedes-AMG GT 63 S", "bmw", "m4"),
        ("M-BENZ C43 AMG better than BeeMW M340i", "mercedes", "c43"),

        # Regional variations
        ("Merci C200 Avantgarde Line", "mercedes", "c200"),
        ("Bee-Em-Double-U 320i M Sport", "bmw", "320i"),
        ("Mercy E300 AMG Premium", "mercedes", "e300"),

        # Edge cases with noise
        ("Customer: Mercedes-AMG C 43, Plate: B1234EF", "mercedes", "c43"),
        ("NEW BMW M440i xDrive Gran Coupe #12345", "bmw", "4-series"),
        ("THE BEST Mercedes-AMG E 53 4MATIC+ 2023", "mercedes", "e53")
    ]

    print("\nTesting comprehensive Mercedes and BMW variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_mercedes_comprehensive()