from car_wash_processor import CarWashDataProcessor
import logging

logging.basicConfig(level=logging.INFO)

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
        ("Vellfire Executive Lounge Hybrid B9876PQR", "toyota", "vellfire")
    ]

    print("\nTesting Toyota additional variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:  # Handle None returns
                brand, model = "", ""

            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_jeep_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        ("Jeep Wrangler Rubicon 4xe B1234ABC", "jeep", "wrangler"),
        ("WRANGLER UNLIMITED SPORT BAK5678", "jeep", "wrangler"),
        ("Jeep Wrangler Sahara 2-Door B9012XYZ", "jeep", "wrangler"),
        ("Wrangler JL Rubicon 392 B3456DEF", "jeep", "wrangler")
    ]

    print("\nTesting Jeep Wrangler variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:  # Handle None returns
                brand, model = "", ""

            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_kia_carnival_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        ("KIA Carnival Premium 11 Seater B1234ABC", "kia", "carnival"),
        ("CARNIVAL GRAND LIMOUSINE BAK5678", "kia", "carnival"),
        ("Kia Carnival Hi-Limousine VIP B9012XYZ", "kia", "carnival")
    ]

    print("\nTesting KIA Carnival variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:  # Handle None returns
                brand, model = "", ""

            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_hyundai_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # H1/Starex variants
        ("Hyundai H1 Royale B1234ABC", "hyundai", "h1"),
        ("H-1 CRDI BAK5678", "hyundai", "h1"),
        ("HYUNDAI STAREX VAN B9012XYZ", "hyundai", "h1"),
        ("H1 Cargo 2.5 B3456DEF", "hyundai", "h1"),
        ("H-One Passenger B7890GHI", "hyundai", "h1"),

        # Other Hyundai models
        ("Hyundai Santa Fe Limited B1357JKL", "hyundai", "santa fe"),
        ("HYUNDAI TUCSON N Line B2468MNO", "hyundai", "tucson"),
        ("Hyundai Palisade Calligraphy B9876PQR", "hyundai", "palisade"),
        ("ACCENT GLS CVT B5432STU", "hyundai", "accent"),
        ("Hyundai Elantra N Line B8765VWX", "hyundai", "elantra")
    ]

    print("\nTesting Hyundai model variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:
                brand, model = "", ""
            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_nissan_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # X-Trail variants
        ("Nissan X-Trail 2.5 B1234ABC", "nissan", "x-trail"),
        ("X-TRAIL T32 BAK5678", "nissan", "x-trail"),
        ("NISSAN XTRAIL Sport Style B9012XYZ", "nissan", "x-trail"),
        ("X-Trail e-POWER B3456DEF", "nissan", "x-trail"),

        # Livina variants
        ("Nissan Grand Livina XV B7890GHI", "nissan", "livina"),
        ("LIVINA VL AUTECH B1357JKL", "nissan", "livina"),
        ("Nissan Livina XR B2468MNO", "nissan", "livina"),

        # Serena variants
        ("Nissan Serena Highway Star B9876PQR", "nissan", "serena"),
        ("SERENA e-POWER B5432STU", "nissan", "serena"),
        ("Nissan Serena Autech B8765VWX", "nissan", "serena")
    ]

    print("\nTesting Nissan model variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:
                brand, model = "", ""
            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_mitsubishi_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Xpander variants
        ("Mitsubishi Xpander Ultimate B1234ABC", "mitsubishi", "xpander"),
        ("All New XPANDER CROSS BAK5678", "mitsubishi", "xpander"),
        ("Mitsubishi Xpander Sport GLS B9012XYZ", "mitsubishi", "xpander"),

        # Pajero variants
        ("Mitsubishi Pajero Sport Dakar B3456DEF", "mitsubishi", "pajero sport"),
        ("PAJERO SPORT 4x4 Ultimate B7890GHI", "mitsubishi", "pajero sport"),
        ("Mitsubishi Pajero Exceed B1357JKL", "mitsubishi", "pajero"),

        # Outlander variants
        ("Mitsubishi Outlander PHEV B2468MNO", "mitsubishi", "outlander"),
        ("OUTLANDER Sport 4WD B9876PQR", "mitsubishi", "outlander"),
        ("Mitsubishi Outlander Hybrid B5432STU", "mitsubishi", "outlander"),

        # Eclipse Cross variants
        ("Mitsubishi Eclipse Cross B8765VWX", "mitsubishi", "eclipse cross"),
        ("ECLIPSE CROSS PHEV Ultimate B4321YZ", "mitsubishi", "eclipse cross"),

        # Triton variants
        ("Mitsubishi Triton Athlete B1111BBB", "mitsubishi", "triton"),
        ("TRITON 4x4 Ultimate B2222CCC", "mitsubishi", "triton"),
        ("Mitsubishi Triton Exceed B3333DDD", "mitsubishi", "triton")
    ]

    print("\nTesting Mitsubishi model variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:
                brand, model = "", ""
            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

def test_hyundai_h1_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # H1/Starex variants with different naming patterns
        ("Hyundai H1 Royale B1234ABC", "hyundai", "h1"),
        ("H-1 CRDI BAK5678", "hyundai", "h1"),
        ("HYUNDAI STAREX VAN B9012XYZ", "hyundai", "h1"),
        ("H1 Cargo 2.5 B3456DEF", "hyundai", "h1"),
        ("H-One Passenger B7890GHI", "hyundai", "h1"),
        ("Starex Deluxe B1357JKL", "hyundai", "h1"),
        ("H1 Minibus B2468MNO", "hyundai", "h1"),
        ("H-1 Royal B9876PQR", "hyundai", "h1"),

        # Other Hyundai models to ensure H1 detection doesn't affect them
        ("Hyundai Santa Fe Limited B5432STU", "hyundai", "santa fe"),
        ("HYUNDAI TUCSON N Line B8765VWX", "hyundai", "tucson"),
        ("Hyundai Palisade Calligraphy B4321YZ", "hyundai", "palisade"),
        ("ACCENT GLS CVT B1111BBB", "hyundai", "accent"),
        ("Hyundai Elantra N Line B2222CCC", "hyundai", "elantra")
    ]

    print("\nTesting Hyundai H1/Starex variants...\n")
    for test_input, expected_brand, expected_model in test_cases:
        try:
            brand, model = processor.extract_brand_model(test_input)
            if brand is None or model is None:
                brand, model = "", ""
            print(f"Input: {test_input}")
            print(f"Expected Brand: {expected_brand}, Got: {brand}")
            print(f"Expected Model: {expected_model}, Got: {model}")
            print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
            print("-" * 50)
        except Exception as e:
            print(f"Error processing test case: {test_input}")
            print(f"Error: {str(e)}")
            print("-" * 50)

if __name__ == "__main__":
    # Run all test cases
    test_toyota_additional_variants()
    test_jeep_variants()
    test_kia_carnival_variants()
    test_nissan_variants()
    test_mitsubishi_variants()
    test_hyundai_variants()
    test_hyundai_h1_variants()