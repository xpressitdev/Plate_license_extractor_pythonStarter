from car_wash_processor import CarWashDataProcessor

def test_toyota_additional_models():
    processor = CarWashDataProcessor()

    test_cases = [
        # Vios variants
        ("Toyota Vios G 1.5 CVT B1234ABC", "toyota", "vios"),
        ("VIOS E MT BAK5678", "toyota", "vios"),
        ("Toyota New Vios TRD B9012XYZ", "toyota", "vios"),
        ("All New Vios 1.5 G B3456DEF", "toyota", "vios"),

        # Corolla variants
        ("Toyota Corolla Altis 1.8 B7890GHI", "toyota", "corolla altis"),
        ("COROLLA CROSS HYBRID B1357JKL", "toyota", "corolla cross"),
        ("Toyota Corolla 2.0 V B2468MNO", "toyota", "corolla"),
        ("All New Corolla Hybrid B9876PQR", "toyota", "corolla"),

        # Alphard variants
        ("Toyota Alphard Royal Lounge B5432STU", "toyota", "alphard royal lounge"),
        ("ALPHARD EXECUTIVE LOUNGE 3.5 B8765VWX", "toyota", "alphard executive lounge"),
        ("Toyota Alphard Hybrid B4321YZ", "toyota", "alphard"),
        ("All New Alphard G B1111BBB", "toyota", "alphard")
    ]

    print("\nTesting Toyota additional models...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_toyota_additional_models()
