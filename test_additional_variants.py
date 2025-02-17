from car_wash_processor import CarWashDataProcessor

def test_toyota_additional_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Hilux variants
        ("Toyota Hilux Revo 4x4 B1234ABC", "toyota", "hilux revo"),
        ("HILUX D-CAB 2.4 Diesel BAK5678", "toyota", "hilux d-cab"),
        ("Toyota Hilux Double Cabin V B9012XYZ", "toyota", "hilux d-cab"),
        ("Hilux Single Cabin G B3456DEF", "toyota", "hilux"),

        # Vellfire variants
        ("Toyota Vellfire Royal Lounge B7890GHI", "toyota", "vellfire royal lounge"),
        ("VELLFIRE Golden Eyes Edition B1357JKL", "toyota", "vellfire golden eyes"),
        ("Toyota Vellfire ZG 2.5 B2468MNO", "toyota", "vellfire zg"),
        ("Vellfire Executive Lounge Hybrid B9876PQR", "toyota", "vellfire"),
    ]

    print("\nTesting Toyota additional variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_jeep_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Wrangler variants - expecting standardized "wrangler" output
        ("Jeep Wrangler Rubicon 4xe B1234ABC", "jeep", "wrangler"),
        ("WRANGLER UNLIMITED SPORT BAK5678", "jeep", "wrangler"),
        ("Jeep Wrangler Sahara 2-Door B9012XYZ", "jeep", "wrangler"),
        ("Wrangler JL Rubicon 392 B3456DEF", "jeep", "wrangler"),
        ("JEEP WRANGLER SPORT 4-DOOR", "jeep", "wrangler"),
        ("Wrangler Unlimited Sahara 4xe", "jeep", "wrangler")
    ]

    print("\nTesting Jeep Wrangler variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

def test_kia_carnival_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Carnival variants - expecting standardized "carnival" output
        ("KIA Carnival Premium 11 Seater B1234ABC", "kia", "carnival"),
        ("CARNIVAL GRAND LIMOUSINE BAK5678", "kia", "carnival"),
        ("Kia Carnival Hi-Limousine VIP B9012XYZ", "kia", "carnival"),
        ("All New Carnival Prestige 7 Seater B3456DEF", "kia", "carnival"),
    ]

    print("\nTesting KIA Carnival variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_toyota_additional_variants()
    test_jeep_variants()
    test_kia_carnival_variants()