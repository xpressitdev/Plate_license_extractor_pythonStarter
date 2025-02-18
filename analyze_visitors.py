import pandas as pd
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_frequent_visitors(input_file):
    """Analyze and generate report for top 20 frequent visitors."""
    try:
        logger.info(f"Loading Excel file: {input_file}")
        # Read the Excel file
        df = pd.read_excel(input_file)
        
        # Check if required columns exist
        required_columns = ['License_Plate', 'Extracted_Brand', 'Extracted_Model', 'Order Total']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            logger.error(f"Missing required columns: {missing_columns}")
            return False

        # Group by License Plate and calculate metrics
        visitor_stats = df.groupby('License_Plate').agg({
            'License_Plate': 'count',  # Count visits
            'Extracted_Brand': lambda x: x.iloc[-1],  # Get most recent brand
            'Extracted_Model': lambda x: x.iloc[-1],  # Get most recent model
            'Order Total': 'sum'  # Sum all orders
        }).rename(columns={'License_Plate': 'Visit_Count'})

        # Sort by visit count and get top 20
        top_visitors = visitor_stats.sort_values('Visit_Count', ascending=False).head(20)
        
        # Reset index to make License_Plate a column
        top_visitors.reset_index(inplace=True)
        
        # Reorder columns
        top_visitors = top_visitors[['License_Plate', 'Visit_Count', 'Extracted_Brand', 
                                   'Extracted_Model', 'Order Total']]

        # Format the Order Total column
        top_visitors['Order Total'] = top_visitors['Order Total'].round(2)

        logger.info("Creating Excel writer")
        # Write to a new sheet in the same Excel file
        with pd.ExcelWriter(input_file, engine='openpyxl', mode='a') as writer:
            # Remove the sheet if it already exists
            if 'Top 20 Visitors' in writer.book.sheetnames:
                idx = writer.book.sheetnames.index('Top 20 Visitors')
                writer.book.remove(writer.book.worksheets[idx])
            
            # Write the new data
            top_visitors.to_excel(writer, sheet_name='Top 20 Visitors', index=False)
            
            # Auto-adjust columns width
            worksheet = writer.sheets['Top 20 Visitors']
            for column in worksheet.columns:
                max_length = 0
                column = [cell for cell in column]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                worksheet.column_dimensions[column[0].column_letter].width = adjusted_width

        logger.info("Analysis completed successfully")
        logger.info(f"\nTop 20 visitors summary:")
        logger.info(f"Total visits from top 20: {top_visitors['Visit_Count'].sum()}")
        logger.info(f"Total revenue from top 20: {top_visitors['Order Total'].sum():.2f}")
        
        return True

    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("\nUsage: python analyze_visitors.py processed_file.xlsx")
        sys.exit(1)

    input_file = sys.argv[1]
    analyze_frequent_visitors(input_file)
