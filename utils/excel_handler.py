"""
Excel file operations for saving product data
"""

import pandas as pd
import os
from datetime import datetime
from config.settings import OUTPUT_DIR, EXCEL_FILENAME_PREFIX, EXCEL_COLUMNS
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ExcelHandler:
    """Handles all Excel file operations"""
    
    def __init__(self):
        """Initialize Excel handler and create output directory"""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        self.filename = self._generate_filename()
        
    def _generate_filename(self):
        """Generate filename with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(OUTPUT_DIR, f"{EXCEL_FILENAME_PREFIX}_{timestamp}.xlsx")
    
    def save_products(self, products):
        """
        Save products to Excel file
        
        Args:
            products: List of product dictionaries
            
        Returns:
            str: Path to saved file
        """
        try:
            if not products:
                logger.warning("No products to save")
                return None
            
            # Convert products to DataFrame
            df = pd.DataFrame(products)
            
            # Reorder columns to match EXCEL_COLUMNS
            available_columns = [col for col in EXCEL_COLUMNS if col in df.columns]
            df = df[available_columns]
            
            # Save to Excel with formatting
            with pd.ExcelWriter(self.filename, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Products')
                
                # Get the worksheet
                worksheet = writer.sheets['Products']
                
                # Auto-adjust column widths
                for idx, col in enumerate(df.columns, 1):
                    max_length = max(
                        df[col].astype(str).apply(len).max(),
                        len(col)
                    )
                    adjusted_width = min(max_length + 2, 50)  # Cap at 50
                    worksheet.column_dimensions[chr(64 + idx)].width = adjusted_width
                
                # Make header bold
                for cell in worksheet[1]:
                    cell.font = cell.font.copy(bold=True)
            
            logger.info(f"✅ Successfully saved {len(products)} products to {self.filename}")
            return self.filename
            
        except Exception as e:
            logger.error(f"❌ Error saving to Excel: {str(e)}", exc_info=True)
            return None
    
    def append_products(self, products, existing_file=None):
        """
        Append products to existing Excel file or create new one
        
        Args:
            products: List of product dictionaries
            existing_file: Path to existing file (optional)
            
        Returns:
            str: Path to file
        """
        try:
            file_to_use = existing_file or self.filename
            
            if os.path.exists(file_to_use):
                # Read existing data
                existing_df = pd.read_excel(file_to_use)
                new_df = pd.DataFrame(products)
                
                # Combine and remove duplicates based on Product URL
                combined_df = pd.concat([existing_df, new_df], ignore_index=True)
                combined_df = combined_df.drop_duplicates(subset=['Product URL'], keep='last')
                
                # Save combined data
                combined_df.to_excel(file_to_use, index=False)
                logger.info(f"✅ Appended {len(products)} products to {file_to_use}")
            else:
                # Create new file
                return self.save_products(products)
            
            return file_to_use
            
        except Exception as e:
            logger.error(f"❌ Error appending to Excel: {str(e)}", exc_info=True)
            return None
