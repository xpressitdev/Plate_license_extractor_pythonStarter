import pandas as pd
import re
from vehicle_data import (
    VEHICLE_BRANDS,
    LICENSE_PLATE_PATTERNS,
    normalize_brand_name,
    get_brand_models
)
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CarWashDataProcessor:
    def __init__(self):
        self.df = None

    def read_excel(self, file_path):
        """Read Excel file with simplified error handling."""
        try:
            # Check if file exists and has content
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return False

            file_size = os.path.getsize(file_path)
            if file_size == 0:
                logger.error(f"File is empty: {file_path}")
                return False

            logger.info(f"Found file {file_path} with size {file_size} bytes")

            # Try reading with openpyxl first
            try:
                logger.info("Attempting to read with openpyxl")
                self.df = pd.read_excel(file_path, engine='openpyxl')
                logger.info("Successfully read file with openpyxl")
                return True
            except Exception as e:
                logger.warning(f"Failed to read with openpyxl: {str(e)}")

                # Try xlrd as fallback
                try:
                    logger.info("Attempting to read with xlrd")
                    self.df = pd.read_excel(file_path, engine='xlrd')
                    logger.info("Successfully read file with xlrd")
                    return True
                except Exception as e:
                    logger.error(f"Failed to read with xlrd: {str(e)}")
                    return False

        except Exception as e:
            logger.error(f"Critical error reading Excel file: {str(e)}")
            return False

    def extract_license_plate(self, text):
        """Extract license plate number from text."""
        if pd.isna(text):
            return None

        text = str(text).upper()
        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate = match.group(1)  # Use capturing group
                # Normalize format: remove extra spaces and standardize separators
                plate = re.sub(r'\s+', ' ', plate).strip()
                # Verify plate format (must start with B or K)
                if re.match(r'^[BK]', plate):
                    return plate
        return None

    def extract_brand_model(self, text):
        """Extract car brand and model from text."""
        if pd.isna(text):
            return None, None

        text = str(text).lower().strip()
        words = text.split()

        # First try to find a brand
        brand = None
        for word in words:
            normalized_brand = normalize_brand_name(word)
            if normalized_brand in VEHICLE_BRANDS:
                brand = normalized_brand
                break

        if not brand:
            return None, None

        # Then look for a model belonging to that brand
        model = None
        models = get_brand_models(brand)
        for model_name in models:
            if model_name in text:
                model = model_name
                break

        return brand, model

    def process_notes(self):
        """Process the Item Notes column to extract vehicle information."""
        if self.df is None:
            logger.error("No data loaded. Please read Excel file first.")
            return False

        try:
            if 'Item Notes' not in self.df.columns:
                logger.error("Column 'Item Notes' not found in the Excel file")
                logger.info(f"Available columns: {', '.join(self.df.columns)}")
                return False

            # Create new columns for extracted data
            self.df['Extracted_License_Plate'] = None
            self.df['Extracted_Brand'] = None
            self.df['Extracted_Model'] = None

            # Process each row
            for idx, row in self.df.iterrows():
                notes = row.get('Item Notes', '')
                logger.debug(f"Processing row {idx}, notes: {notes}")

                # Extract information
                license_plate = self.extract_license_plate(notes)
                brand, model = self.extract_brand_model(notes)

                # Update DataFrame
                self.df.at[idx, 'Extracted_License_Plate'] = license_plate
                self.df.at[idx, 'Extracted_Brand'] = brand
                self.df.at[idx, 'Extracted_Model'] = model

            logger.info("Successfully processed notes and extracted vehicle information")
            return True

        except Exception as e:
            logger.error(f"Error processing notes: {str(e)}")
            return False

    def save_processed_data(self, output_path=None):
        """Save processed data to a new Excel file."""
        if self.df is None:
            logger.error("No data to save. Please process data first.")
            return False

        try:
            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"processed_car_wash_data_{timestamp}.xlsx"

            self.df.to_excel(output_path, index=False)
            logger.info(f"Successfully saved processed data to: {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error saving processed data: {str(e)}")
            return False

def main():
    # Initialize processor
    processor = CarWashDataProcessor()

    try:
        # Read input file
        input_file = "attached_assets/Master Data Cuci Xpress Sales (4).xlsx"
        logger.info(f"Attempting to read file: {input_file}")

        if not processor.read_excel(input_file):
            logger.error("Failed to read input file. Exiting.")
            return

        # Process the data
        if not processor.process_notes():
            logger.error("Failed to process notes. Exiting.")
            return

        # Save processed data
        processor.save_processed_data()

    except Exception as e:
        logger.error(f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()