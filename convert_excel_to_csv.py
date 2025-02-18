import pandas as pd
import sys
import os
import logging
import psutil
import time
from datetime import datetime
import openpyxl

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def convert_excel_to_csv(input_file):
    """Convert Excel file to CSV format with enhanced progress logging."""
    try:
        # Check file exists and size
        if not os.path.exists(input_file):
            logger.error(f"File not found: {input_file}")
            return False

        file_size = os.path.getsize(input_file)
        logger.info(f"Found file {input_file} with size {file_size/1024/1024:.2f} MB")

        # Log memory usage before reading
        process = psutil.Process()
        mem_before = process.memory_info().rss / 1024 / 1024  # in MB
        logger.info(f"Memory usage before reading: {mem_before:.2f} MB")

        # Record start time
        start_time = time.time()
        logger.info(f"Starting conversion at {datetime.now().strftime('%H:%M:%S')}")

        # First check sheet names and data using openpyxl directly
        logger.info("Checking Excel file structure...")
        wb = openpyxl.load_workbook(input_file, read_only=True)
        sheet_names = wb.sheetnames
        logger.info(f"Found sheets: {', '.join(sheet_names)}")

        # Use first sheet by default or find the one with most data
        target_sheet = sheet_names[0]
        max_rows = wb[target_sheet].max_row
        logger.info(f"Selected sheet '{target_sheet}' with {max_rows} rows")
        wb.close()

        # Try reading with xlrd first (faster for simple Excel files)
        try:
            logger.info("Attempting to read with xlrd engine...")
            df = pd.read_excel(input_file, engine='xlrd')
        except Exception as e:
            logger.warning(f"xlrd engine failed: {str(e)}")
            logger.info("Falling back to openpyxl engine...")
            # If xlrd fails, try with openpyxl
            df = pd.read_excel(input_file, engine='openpyxl')

        # Log completion time and memory usage
        end_time = time.time()
        mem_after = process.memory_info().rss / 1024 / 1024
        logger.info(f"Excel read completed in {end_time - start_time:.2f} seconds")
        logger.info(f"Memory usage after reading: {mem_after:.2f} MB")
        logger.info(f"Memory increase: {mem_after - mem_before:.2f} MB")
        logger.info(f"Total rows read: {len(df)}")
        logger.info(f"Columns found: {', '.join(df.columns)}")

        # Create output filename
        output_file = os.path.splitext(input_file)[0] + '.csv'

        # Save to CSV with progress logging
        logger.info(f"Starting CSV conversion at {datetime.now().strftime('%H:%M:%S')}")
        csv_start = time.time()
        df.to_csv(output_file, index=False)
        csv_end = time.time()

        logger.info(f"CSV conversion completed in {csv_end - csv_start:.2f} seconds")
        logger.info(f"Output file: {output_file}")
        logger.info(f"Total process time: {csv_end - start_time:.2f} seconds")

        return output_file

    except Exception as e:
        logger.error(f"An error occurred during conversion: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("\nUsage: python convert_excel_to_csv.py your_file.xlsx")
        sys.exit(1)

    input_file = sys.argv[1]
    convert_excel_to_csv(input_file)