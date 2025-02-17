from car_wash_processor import CarWashDataProcessor

def test_mazda_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Number series variants
        ("Mazda 3 Sport B1234ABC", "mazda", "mazda3"),
        ("MAZDA3 TOURING BAK5678", "mazda", "mazda3"),
        ("Mazda 6 Grand Touring B9012XYZ", "mazda", "mazda6"),
        ("Mazda2 Signature B3456DEF", "mazda", "mazda2"),

        # CX series variants
        ("Mazda CX-5 Sport B7890GHI", "mazda", "cx-5"),
        ("CX-30 TOURING B1357JKL", "mazda", "cx-3"),
        ("Mazda CX-9 Signature B2468MNO", "mazda", "cx-9"),
        ("CX-60 Carbon Edition B9876PQR", "mazda", "cx-60"),

        # MX-5 variants
        ("Mazda MX-5 RF B5432STU", "mazda", "mx-5"),
        ("MX5 Club B8765VWX", "mazda", "mx-5"),
        ("Mazda Miata Grand Touring B4321YZ", "mazda", "mx-5"),

        # BT-50 variants
        ("Mazda BT-50 Thunder B1111BBB", "mazda", "bt-50"),
        ("BT50 GT B2222CCC", "mazda", "bt-50"),
        ("Mazda BT-50 XTR B3333DDD", "mazda", "bt-50")
    ]

    print("\nTesting Mazda model variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_mazda_variants()
