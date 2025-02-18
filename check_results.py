import pandas as pd
import os

def check_processed_data():
    # Find the most recent processed file
    processed_files = sorted([f for f in os.listdir('.') if f.startswith('processed_')])
    if not processed_files:
        print("No processed files found")
        return

    latest_file = processed_files[-1]
    print(f"\nAnalyzing file: {latest_file}")

    # Try different Excel engines
    for engine in ['openpyxl', 'xlrd']:
        try:
            df = pd.read_excel(latest_file, engine=engine)
            break
        except Exception as e:
            print(f"Failed to read with {engine}: {str(e)}")
    else:
        print("Could not read the Excel file with any available engine")
        return

    # Display column names
    print("\nColumns in the file:")
    for col in df.columns:
        print(f"- {col}")

    # Show sample rows with actual content
    print("\nSample rows with extracted information:")
    print("=" * 100)
    for _, row in df.iterrows():
        print(f"Original Note: {row['Item Notes']}")
        print(f"License Plate: {row.get('License_Plate', 'N/A')}")
        print(f"Brand: {row.get('Extracted_Brand', 'N/A')}")
        print(f"Model: {row.get('Extracted_Model', 'N/A')}")
        print("-" * 100)

    print("\nSummary statistics:")
    print(f"Total rows: {len(df)}")
    print(f"Rows with license plates: {df['License_Plate'].notna().sum()}")
    print(f"Rows with brands: {df['Extracted_Brand'].notna().sum()}")
    print(f"Rows with models: {df['Extracted_Model'].notna().sum()}")

if __name__ == "__main__":
    check_processed_data()