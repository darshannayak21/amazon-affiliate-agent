"""
Main script to run Amazon Affiliate Automation
"""

import sys
from datetime import datetime
from config.settings import (
    CATEGORIES, ACTIVE_CATEGORIES, PRODUCTS_TO_EXTRACT,
    GEMINI_API_KEY, AMAZON_AFFILIATE_TAG, VALIDATION_CRITERIA
)
from scrapers.amazon_scraper import AmazonScraper
from llm.gemini_client import GeminiClient
from utils.excel_handler import ExcelHandler
from utils.logger import setup_logger, log_product_info

logger = setup_logger("main")


def print_banner():
    """Print application banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║     AMAZON AFFILIATE AUTOMATION SYSTEM                    ║
    ║     Powered by Gemini AI & SeleniumBase                   ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_configuration():
    """Check if all required configuration is set"""
    errors = []
    warnings = []
    
    if not GEMINI_API_KEY:
        errors.append("❌ GEMINI_API_KEY not set in .env file")
    
    if not AMAZON_AFFILIATE_TAG:
        warnings.append("⚠️  AMAZON_AFFILIATE_TAG not set (regular Amazon links will be used)")
    
    # Show warnings but don't stop
    for warning in warnings:
        logger.warning(warning)
    
    # Only stop for critical errors
    if errors:
        for error in errors:
            logger.error(error)
        logger.error("❌ Configuration check failed. Please fix errors and try again.")
        return False
    
    logger.info("✅ Configuration validated")
    return True


def process_product(product, category_info, gemini_client, scraper):
    """Process a single product - SIMPLIFIED VERSION WITHOUT LLM"""
    try:
        # Skip LLM filtering - accept all products
        logger.info(f"✅ Auto-accepting: {product['name'][:50]}...")
        
        # Generate simple caption without LLM
        caption = f"Check out this amazing {product['name']} at just ₹{product['price']}! Great value for money. 🛍️"
        product['caption'] = caption
        
        # Set default quality score
        product['quality_score'] = 8.0
        product['validation_reason'] = "Auto-approved (LLM disabled)"
        
        # Generate affiliate link
        product['affiliate_link'] = scraper._generate_affiliate_link(product['url'])
        
        # Add metadata
        product['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        product['category'] = category_info['name']
        
        logger.info(f"✅ Product processed successfully")
        return product
        
    except Exception as e:
        logger.error(f"❌ Error processing product: {str(e)}", exc_info=True)
        return None



def main():
    """Main execution function"""
    print_banner()
    
    # Check configuration
    logger.info("🔧 Checking configuration...")
    if not check_configuration():
        sys.exit(1)
    
    # Initialize components
    logger.info("🚀 Initializing components...")
    
    try:
        scraper = AmazonScraper()
        gemini_client = GeminiClient()
        excel_handler = ExcelHandler()
    except Exception as e:
        logger.error(f"❌ Failed to initialize components: {str(e)}")
        sys.exit(1)
    
    # Determine which categories to process
    categories_to_process = ACTIVE_CATEGORIES or list(CATEGORIES.keys())
    logger.info(f"📦 Processing {len(categories_to_process)} categories: {', '.join(categories_to_process)}")
    
    # Process each category
    all_approved_products = []
    
    for category_key in categories_to_process:
        if category_key not in CATEGORIES:
            logger.warning(f"⚠️  Category '{category_key}' not found in settings, skipping")
            continue
        
        category_info = CATEGORIES[category_key]
        logger.info(f"\n{'='*60}")
        logger.info(f"📂 PROCESSING CATEGORY: {category_info['name']}")
        logger.info(f"{'='*60}\n")
        
        # Scrape products
        logger.info("🕷️  Starting web scraping...")
        raw_products = scraper.scrape_products(
            category_info['url'],
            category_info,
            max_products=PRODUCTS_TO_EXTRACT * 3  # Scrape extra for filtering
        )
        
        if not raw_products:
            logger.warning(f"⚠️  No products found for category {category_info['name']}")
            continue
        
        logger.info(f"✅ Scraped {len(raw_products)} raw products")
        
        # Process products through LLM pipeline
        logger.info("\n🤖 Processing products through AI pipeline...")
        approved_count = 0
        
        for idx, product in enumerate(raw_products, 1):
            logger.info(f"\n--- Product {idx}/{len(raw_products)} ---")
            
            processed = process_product(product, category_info, gemini_client, scraper)
            
            if processed:
                all_approved_products.append(processed)
                approved_count += 1
                logger.info(f"✅ Product approved ({approved_count}/{PRODUCTS_TO_EXTRACT})")
                
                # Stop if we have enough products for this category
                if approved_count >= PRODUCTS_TO_EXTRACT:
                    logger.info(f"🎯 Reached target of {PRODUCTS_TO_EXTRACT} products for this category")
                    break
            
            # Small delay to respect API rate limits
            import time
            time.sleep(1)
        
        logger.info(f"\n✅ Category {category_info['name']} complete: {approved_count} products approved")
    
    # Save to Excel
    logger.info(f"\n{'='*60}")
    logger.info(f"💾 SAVING RESULTS")
    logger.info(f"{'='*60}\n")
    
    if all_approved_products:
        # Prepare data for Excel
        excel_data = []
        for product in all_approved_products:
            excel_data.append({
                "Product Name": product.get('name', ''),
                "Category": product.get('category', ''),
                "Original Price (INR)": product.get('original_price', ''),
                "Discounted Price (INR)": product.get('price', ''),
                "Discount %": product.get('discount', 0),
                "Rating": product.get('rating', ''),
                "Number of Reviews": product.get('reviews', ''),
                "Product URL": product.get('url', ''),
                "Affiliate Link": product.get('affiliate_link', ''),
                "Caption": product.get('caption', ''),
                "Quality Score": product.get('quality_score', ''),
                "Timestamp": product.get('timestamp', '')
            })
        
        filepath = excel_handler.save_products(excel_data)
        
        if filepath:
            logger.info(f"\n{'='*60}")
            logger.info(f"🎉 SUCCESS! Process complete!")
            logger.info(f"{'='*60}")
            logger.info(f"✅ Total products approved: {len(all_approved_products)}")
            logger.info(f"📁 Excel file saved: {filepath}")
            logger.info(f"{'='*60}\n")
        else:
            logger.error("❌ Failed to save Excel file")
    else:
        logger.warning("⚠️  No products were approved. Try adjusting your criteria in settings.py")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Process interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n\n❌ Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)
