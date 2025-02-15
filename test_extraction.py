import pandas as pd
from car_wash_processor import CarWashDataProcessor

def test_and_print_results():
    # Initialize processor
    processor = CarWashDataProcessor()

    # Test cases for license plate extraction
    test_notes = [
        "B 1234 ABC TOYOTA AVANZA",
        "HONDA JAZZ B1234ABC",
        "B-1234-ABC SUZUKI",
        "KG 5678 XY DAIHATSU XENIA",
        "MERCY C200 B 789 DEF",
        "Mini CooperOne BAK9007",
        "Audi BAQ4455",
        "Mitsubishi HVAC BAK2440",
        "BAH3918 RENAULT SCENIC",
        "BAA 5887 KIA",
        "Toyota estima KM889",
        "BAF7730 MAZDA",
        "MAZDA 3 B 456 XYZ",
        # Additional test cases for fuzzy matching
        "Mercys C300 AMG",  # Should match Mercedes
        "BMW Series3",      # Should match BMW 3-series
        "Hondda HRV",       # Should match Honda HR-V
        "toyotta innova",   # Should match Toyota Innova
        "MITS XPANDER",     # Should match Mitsubishi Xpander
        "MERCEDEZ BENZ C200", # Should match Mercedes C200
        "Mini Coper",       # Should match Mini Cooper
        "DHAT XENIA"        # Should match Daihatsu Xenia
    ]

    print("Testing extraction functions...")
    print("\nLicense Plate Extraction Results:")
    for note in test_notes:
        plate = processor.extract_license_plate(note)
        brand, model = processor.extract_brand_model(note)
        print(f"\nInput: {note}")
        print(f"Extracted Plate: {plate}")
        print(f"Extracted Brand: {brand}")
        print(f"Extracted Model: {model}")

if __name__ == "__main__":
    test_and_print_results()