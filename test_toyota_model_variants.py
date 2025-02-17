from car_wash_processor import CarWashDataProcessor
import logging

logging.basicConfig(level=logging.INFO)

def test_toyota_model_variants():
    processor = CarWashDataProcessor()

    test_cases = [
        # Fortuner variants with engine sizes and packages
        ("Toyota Fortuner VRZ 4x2 2.4 B1234ABC", "toyota", "fortuner vrz"),
        ("FORTUNER 2.8 VRZ 4x4 TRD Sportivo BAK5678", "toyota", "fortuner vrz"),
        ("Toyota Fortuner 2.4 G B9012XYZ", "toyota", "fortuner"),
        ("Fortuner TRD Sportivo Diesel B3456DEF", "toyota", "fortuner"),
        ("FORTUNER VRZ TRD Sportivo 4x4", "toyota", "fortuner vrz"),  # Additional VRZ test
        ("Toyota Fortuner VRZ 2.8L 4x4", "toyota", "fortuner vrz"),   # Additional VRZ test

        # Innova variants with engine sizes
        ("Kijang Innova Reborn 2.4 V B7890GHI", "toyota", "innova reborn"),
        ("ALL NEW INNOVA 2.0 G Diesel B1357JKL", "toyota", "innova"),
        ("Toyota Innova Venturer 2.4 Q B2468MNO", "toyota", "innova"),
        ("Kijang Innova 2.4 V AT Diesel", "toyota", "innova"),        # Additional Kijang test
        ("All New Kijang Innova Reborn", "toyota", "innova reborn"),  # Additional Reborn test

        # Avanza variants with transmissions
        ("Great New Avanza Veloz 1.5 AT B9876PQR", "toyota", "avanza veloz"),
        ("ALL NEW AVANZA 1.3 G MT B5432STU", "toyota", "avanza"),
        ("Toyota Avanza 1.5 G CVT B8765VWX", "toyota", "avanza"),
        ("All New Avanza Veloz 1.5 CVT TSS", "toyota", "avanza veloz"),  # Additional Veloz test
        ("Toyota Avanza Veloz 1.5 AT Ultimate", "toyota", "avanza veloz"), # Additional Veloz test

        # Land Cruiser variants with engine types
        ("Toyota Land Cruiser Prado VX V6 B4321YZ", "toyota", "land cruiser prado"),
        ("LAND CRUISER 300 ZX V8 B1111BBB", "toyota", "land cruiser"),
        ("Land Cruiser Prado VX Limited", "toyota", "land cruiser prado"),  # Additional Prado test
        ("Toyota Land Cruiser GX-R V8", "toyota", "land cruiser"),         # Additional LC test

        # Alphard/Vellfire variants with engine sizes
        ("Toyota Alphard 2.5 Hybrid Executive B2222CCC", "toyota", "alphard"),
        ("VELLFIRE 3.5 ZG B3333DDD", "toyota", "vellfire"),
        ("Toyota Alphard Royal Lounge", "toyota", "alphard"),              # Additional Alphard test
        ("Vellfire Golden Eyes Edition", "toyota", "vellfire"),            # Additional Vellfire test

        # Edge cases with multiple variants and specifications
        ("All New Toyota Fortuner VRZ 2.4 4x2 TRD B1212KKK", "toyota", "fortuner vrz"),
        ("GREAT NEW AVANZA VELOZ 1.5 AT CVT TSS B3434LLL", "toyota", "avanza veloz"),
        ("Kijang Innova Reborn Diesel 2.4 V Luxury B5656MMM", "toyota", "innova reborn"),

        # Challenging cases with mixed information
        ("Toyota All New Fortuner 2.8 VRZ 4x4 TRD Sportivo Premium B7878NNN", "toyota", "fortuner vrz"),
        ("Great All New Avanza Veloz TSS CVT B9090PPP", "toyota", "avanza veloz"),
        ("New Kijang Innova 2.0 V Luxury CVT Diesel B1122QQQ", "toyota", "innova")
    ]

    print("\nTesting Toyota model variants comprehensively...\n")
    for test_input, expected_brand, expected_model in test_cases:
        brand, model = processor.extract_brand_model(test_input)
        print(f"Input: {test_input}")
        print(f"Expected Brand: {expected_brand}, Got: {brand}")
        print(f"Expected Model: {expected_model}, Got: {model}")
        print(f"Match: {'✓' if brand.lower() == expected_brand.lower() and model.lower() == expected_model.lower() else '✗'}")
        print("-" * 50)

if __name__ == "__main__":
    test_toyota_model_variants()