import pandas as pd
from datetime import datetime, timedelta
import random

# Create sample data
data = {
    'Date': [],
    'Customer ID': [],
    'Item Notes': [],
    'License_Plate': [],
    'Extracted_Brand': [],
    'Extracted_Model': [],
    'Order Total': []
}

# Generate sample dates
start_date = datetime(2024, 1, 1)
customer_ids = [f'CUST{1000+i}' for i in range(10)]  # 10 unique customers
license_plates = ['B1234ABC', 'BAK5678', 'B9012XYZ', 'B3456DEF', 'B7890GHI',
                 'BAK1011', 'B1213QRS', 'B4567TUV', 'B8901WXY', 'BAK2468']

# Car combinations
cars = [
    ('Toyota', 'Avanza'),
    ('Honda', 'Jazz'),
    ('Mercedes', 'C200'),
    ('Toyota', 'Innova'),
    ('BMW', '320i'),
    ('Honda', 'CRV'),
    ('Daihatsu', 'Xenia'),
    ('Mercedes', 'C300'),
    ('BMW', 'X5'),
    ('Toyota', 'Fortuner')
]

# Generate 50 entries with some customers appearing multiple times
for i in range(50):
    # Select a random customer and their associated data
    cust_idx = random.randint(0, len(customer_ids)-1)

    date = start_date + timedelta(days=random.randint(0, 30))
    data['Date'].append(date)
    data['Customer ID'].append(customer_ids[cust_idx])

    brand, model = cars[cust_idx]
    plate = license_plates[cust_idx]

    # Create Item Notes combining brand and plate
    data['Item Notes'].append(f"{brand} {model} {plate}")
    data['License_Plate'].append(plate)
    data['Extracted_Brand'].append(brand)
    data['Extracted_Model'].append(model)
    data['Order Total'].append(round(random.uniform(50, 200), 2))

# Create DataFrame and save to Excel
df = pd.DataFrame(data)
df.to_excel('test_car_wash_data.xlsx', index=False)

print("Sample data has been created in 'test_car_wash_data.xlsx'")