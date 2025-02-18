from car_wash_processor import CarWashDataProcessor
import logging
import sys
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def process_file(input_file):
    """Process an Excel file and extract vehicle information."""
    try:
        # Check file exists and size
        if not os.path.exists(input_file):
            logger.error(f"File not found: {input_file}")
            return False

        file_size = os.path.getsize(input_file)
        logger.info(f"Found file {input_file} with size {file_size} bytes")

        # Initialize processor
        processor = CarWashDataProcessor()

        # Read the Excel file
        logger.info(f"Reading file: {input_file}")
        logger.info("Attempting to read with openpyxl")
        if not processor.read_excel(input_file):
            logger.error("Failed to read Excel file. Please ensure it's a valid .xlsx file.")
            return False

        total_rows = processor.get_total_rows()
        logger.info(f"Successfully loaded {total_rows} rows from Excel file")

        # Process the notes
        logger.info("Processing vehicle information...")
        if not processor.process_notes():
            logger.error("Error processing notes. Please check if the file contains valid data.")
            return False

        # Save processed data
        output_file = f"processed_{os.path.basename(input_file)}"
        logger.info(f"Saving processed data to: {output_file}")
        if not processor.save_processed_data(output_file):
            logger.error("Error saving processed data.")
            return False

        logger.info(f"\nProcessing completed successfully!")
        logger.info(f"Output file: {output_file}")
        return True

    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("\nUsage: python process_excel.py your_file.xlsx")
        print("\nThis script will process your Excel file and extract:")
        print("- License plate numbers")
        print("- Vehicle brands")
        print("- Vehicle models")
        sys.exit(1)

    input_file = sys.argv[1]
    process_file(input_file)