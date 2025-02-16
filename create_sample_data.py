import pandas as pd
from datetime import datetime, timedelta

# Create sample data
data = {
    'Date': [],
    'Customer ID': [],
    'Item Notes': []
}

# Generate sample dates
start_date = datetime(2024, 1, 1)
for i in range(20):
    date = start_date + timedelta(days=i)
    data['Date'].append(date)
    data['Customer ID'].append(f'CUST{1000+i}')

# Sample car wash notes with various formats
sample_notes = [
    "Toyota Avanza B 1234 ABC",
    "HONDA JAZZ BAK 5678 Silver",
    "B-9012-XYZ Mercedes C200 AMG",
    "T.O.Y.O.T.A Innova KG 3456",
    "Customer: BMW 320i, Plate: B 7890 CD",
    "H.O.N.D.A CRV B1234EFG",
    "dhaitsu xenia BAK4567",
    "MERSEDES C300 B 8901 HIJ",
    "bee-em X5 B2345KLM",
    "ToYoTa*FoRtUnEr B-6789-NOP",
    "Hounda Jazz RS BAK1011",
    "merci c200 B 1213 QRS",
    "TOYOTTA vs HONDA B4567TUV",
    "Customer Car: BMW 320i Sport B 8901 WXY",
    "MERC!!!BENZ C250 AMG BAK2468",
    "daihatsuu xenia B 1357 ABC",
    "mbenz c300 B2468DEF",
    "Jazz RS (HONDA) BAK3579",
    "BMW Series3 B 1470 GHI",
    "Innova Reborn (Grey) B5892JKL"
]

data['Item Notes'] = sample_notes

# Create DataFrame and save to Excel
df = pd.DataFrame(data)
df.to_excel('sample_car_wash_data.xlsx', index=False)

print("Sample data has been created in 'sample_car_wash_data.xlsx'")
