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
        "MERCY C200 B 789 DEF"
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
