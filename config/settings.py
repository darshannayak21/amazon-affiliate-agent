"""
Configuration settings for Amazon Affiliate Automation
Customize all parameters here - price ranges, categories, filters, etc.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =============================================================================
# API CREDENTIALS
# =============================================================================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
AMAZON_AFFILIATE_TAG = os.getenv('AMAZON_AFFILIATE_TAG', '')

# =============================================================================
# SCRAPING SETTINGS - CUSTOMIZE THESE
# =============================================================================

# Number of products to extract per run
PRODUCTS_TO_EXTRACT = 10

# Price range in INR - RELAXED FOR TESTING
MIN_PRICE = 50
MAX_PRICE = 15000

# Minimum product rating (out of 5) - RELAXED
MIN_RATING = 3.5

# Minimum number of reviews - RELAXED
MIN_REVIEWS = 10

# Amazon India domain
AMAZON_DOMAIN = "https://www.amazon.in"

# =============================================================================
# PRODUCT CATEGORIES - SIMPLE SEARCH URLS THAT WORK
# =============================================================================

CATEGORIES = {
    "power_banks": {
        "name": "Power Banks",
        "url": f"{AMAZON_DOMAIN}/s?k=power+bank",
        "keywords": ["power bank", "portable charger"],
        "description": "Portable power banks for students"
    },
    "water_bottles": {
        "name": "Water Bottles",
        "url": f"{AMAZON_DOMAIN}/s?k=water+bottle",
        "keywords": ["water bottle", "insulated bottle"],
        "description": "Water bottles for daily use"
    }
}

# Select which categories to scrape (set to None to scrape all)
ACTIVE_CATEGORIES = None  # Will scrape all categories above

# =============================================================================
# SCRAPER SETTINGS
# =============================================================================

# Browser settings
HEADLESS_MODE = True  # Set to False to see browser window
TIMEOUT_SECONDS = 30
PAGE_LOAD_DELAY = 5  # Increased wait time

# User agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

# Retry settings
MAX_RETRIES = 3
RETRY_DELAY = 5

# =============================================================================
# LLM SETTINGS
# =============================================================================

GEMINI_MODEL = "gemini-2.5-flash"
CAPTION_TEMPERATURE = 0.7
VALIDATION_TEMPERATURE = 0.3
MAX_OUTPUT_TOKENS = 300

# =============================================================================
# OUTPUT SETTINGS
# =============================================================================

OUTPUT_DIR = "output"
EXCEL_FILENAME_PREFIX = "amazon_products"
LOGS_DIR = "logs"

EXCEL_COLUMNS = [
    "Product Name",
    "Category",
    "Original Price (INR)",
    "Discounted Price (INR)",
    "Discount %",
    "Rating",
    "Number of Reviews",
    "Product URL",
    "Affiliate Link",
    "Caption",
    "Quality Score",
    "Timestamp"
]

# =============================================================================
# VALIDATION CRITERIA - RELAXED
# =============================================================================

VALIDATION_CRITERIA = {
    "min_caption_length": 50,
    "max_caption_length": 280,
    "required_elements": ["product benefit"],
    "forbidden_words": ["scam", "fake"],
    "min_quality_score": 6.0  # Lowered from 7.0
}

# =============================================================================
# ERROR MESSAGES
# =============================================================================

ERROR_MESSAGES = {
    "no_api_key": "❌ GEMINI_API_KEY not found in .env file",
    "no_affiliate_tag": "⚠️ AMAZON_AFFILIATE_TAG not found in .env file",
    "scraping_failed": "Failed to scrape products after {retries} retries",
    "llm_error": "LLM API call failed: {error}",
    "no_products_found": "No products found matching criteria"
}
