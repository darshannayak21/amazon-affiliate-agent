"""
Logging configuration for the application
"""

import logging
import os
from datetime import datetime
from config.settings import LOGS_DIR

def setup_logger(name="amazon_affiliate_bot"):
    """
    Setup and configure logger with both file and console handlers
    
    Args:
        name: Logger name
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logs directory if it doesn't exist
    os.makedirs(LOGS_DIR, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )
    
    # File handler - detailed logs
    log_filename = os.path.join(LOGS_DIR, f'run_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler - simpler logs
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_product_info(logger, product, stage=""):
    """
    Log product information in a structured way
    
    Args:
        logger: Logger instance
        product: Product dictionary
        stage: Current processing stage
    """
    logger.info(f"{'='*60}")
    logger.info(f"PRODUCT INFO - {stage}")
    logger.info(f"Name: {product.get('name', 'N/A')}")
    logger.info(f"Price: ₹{product.get('price', 'N/A')}")
    logger.info(f"Rating: {product.get('rating', 'N/A')}")
    logger.info(f"Reviews: {product.get('reviews', 'N/A')}")
    if 'caption' in product:
        logger.info(f"Caption: {product['caption'][:100]}...")
    if 'quality_score' in product:
        logger.info(f"Quality Score: {product['quality_score']}/10")
    logger.info(f"{'='*60}")
