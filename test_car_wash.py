import pandas as pd
from car_wash_processor import CarWashDataProcessor
import logging

logging.basicConfig(level=logging.INFO)

# Create test data with various cases
test_data = {
    'Date': ['2024-01-01'] * 15,
    'Customer ID': [f'CUST{i}' for i in range(1, 16)],
    'Item Notes': [
        "KIA BAZ1077",  # Direct brand
        "FORTUNER BAX7739",  # Model indicating Toyota
        "VITARA BAC6367",  # Model indicating Suzuki
        "CIVIC BC8081",  # Model indicating Honda
        "volkswagen BBA1314",  # Different case
        "vw BAP283",  # Brand alias
        "MERCI c200 BAV9564",  # Brand alias with model
        "bee-em x5 B2345KLM",  # Brand alias with model
        "AUDI BAZ5578",  # Direct brand
        "Toyota Land Cruiser BAK7972",  # Brand with model
        "perodua myvi BAR123",  # Brand with model
        "nissan X-TRAIL BAV8169",  # Brand with model
        "LEXUS rx350 BAK9339",  # Brand with model
        "PROTON x50 BAT3258",  # Brand with model
        "porsche 911 BAM698"  # Brand with model
    ]
}

# Create DataFrame
df = pd.DataFrame(test_data)

# Save test data
df.to_excel('test_car_wash_data.xlsx', index=False)

# Process the test data
processor = CarWashDataProcessor()
if processor.read_excel('test_car_wash_data.xlsx'):
    print("\nSuccessfully read test data file")
    if processor.process_notes():
        print("\nSuccessfully processed notes")
        processor.save_processed_data('test_processed_data.xlsx')
        print("\nSaved processed data")

        # Read and display results
        results = pd.read_excel('test_processed_data.xlsx')
        print("\nTest Results:")
        print(results[['Item Notes', 'Extracted_Brand', 'Extracted_Model', 'License_Plate']])
else:
    print("Failed to read test data file")