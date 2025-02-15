import pandas as pd
import os

def check_processed_data():
    # Read the most recent processed file
    processed_files = sorted([f for f in os.listdir('.') if f.startswith('processed_car_wash_data_')])
    if not processed_files:
        print("No processed files found")
        return

    latest_file = processed_files[-1]
    print(f"\nAnalyzing file: {latest_file}")

    # Read and display sample of processed data
    df = pd.read_excel(latest_file)

    # Show more rows with actual content
    print("\nSample rows with non-empty notes:")
    sample_df = df[df['Item Notes'].notna() & (df['Item Notes'] != '-') & (df['Item Notes'] != '$1 tips')]
    print(sample_df[['Item Notes', 'Extracted_License_Plate', 'Extracted_Brand', 'Extracted_Model']].head(10))

    print("\nSummary statistics:")
    print(f"Total rows: {len(df)}")
    print(f"Rows with non-empty notes: {len(sample_df)}")
    print(f"Rows with extracted license plates: {df['Extracted_License_Plate'].notna().sum()}")
    print(f"Rows with extracted brands: {df['Extracted_Brand'].notna().sum()}")
    print(f"Rows with extracted models: {df['Extracted_Model'].notna().sum()}")

    # Show some examples where we have partial matches
    print("\nSample rows with partial information extracted:")
    partial_matches = df[
        (df['Extracted_License_Plate'].notna() & df['Extracted_Brand'].isna()) |
        (df['Extracted_Brand'].notna() & df['Extracted_License_Plate'].isna())
    ]
    print(partial_matches[['Item Notes', 'Extracted_License_Plate', 'Extracted_Brand', 'Extracted_Model']].head(5))

if __name__ == "__main__":
    import os
    check_processed_data()