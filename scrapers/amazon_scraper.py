"""
Amazon web scraper with anti-detection features
"""

import time
import re
from seleniumbase import Driver
from bs4 import BeautifulSoup
from config.settings import (
    AMAZON_DOMAIN, MIN_PRICE, MAX_PRICE, MIN_RATING, MIN_REVIEWS,
    HEADLESS_MODE, TIMEOUT_SECONDS, PAGE_LOAD_DELAY, USER_AGENT,
    MAX_RETRIES, RETRY_DELAY, AMAZON_AFFILIATE_TAG
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


class AmazonScraper:
    """Scraper for Amazon India with anti-detection"""
    
    def __init__(self):
        """Initialize scraper"""
        self.driver = None
        logger.info("🔧 Initializing Amazon scraper...")
    
    def _init_driver(self):
        """Initialize Selenium driver with stealth mode"""
        try:
            self.driver = Driver(
                uc=True,
                headless=HEADLESS_MODE,
                agent=USER_AGENT
            )
            self.driver.set_page_load_timeout(TIMEOUT_SECONDS)
            logger.info("✅ Browser driver initialized with stealth mode")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to initialize driver: {str(e)}")
            return False
    
    def _close_driver(self):
        """Close browser driver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed")
            except Exception as e:
                logger.warning(f"Error closing driver: {str(e)}")
    
    def _extract_price(self, price_text):
        """Extract numeric price from text"""
        if not price_text:
            return None
        
        try:
            price_str = re.sub(r'[₹,\s]', '', price_text)
            match = re.search(r'[\d.]+', price_str)
            if match:
                return float(match.group())
        except Exception as e:
            logger.debug(f"Error extracting price from '{price_text}': {str(e)}")
        
        return None
    
    def _extract_rating(self, rating_text):
        """Extract numeric rating"""
        if not rating_text:
            return None
        
        try:
            match = re.search(r'([\d.]+)', rating_text)
            if match:
                return float(match.group(1))
        except:
            pass
        
        return None
    
    def _extract_reviews_count(self, reviews_text):
        """Extract number of reviews"""
        if not reviews_text:
            return 0
        
        try:
            reviews_str = re.sub(r'[,\s]', '', reviews_text)
            match = re.search(r'(\d+)', reviews_str)
            if match:
                return int(match.group(1))
        except:
            pass
        
        return 0
    
    def _generate_affiliate_link(self, product_url):
        """Generate affiliate link from product URL"""
        if not AMAZON_AFFILIATE_TAG:
            logger.warning("No affiliate tag configured")
            return product_url
        
        if '?' in product_url:
            return f"{product_url}&tag={AMAZON_AFFILIATE_TAG}"
        else:
            return f"{product_url}?tag={AMAZON_AFFILIATE_TAG}"
    
    def scrape_products(self, category_url, category_info, max_products=20):
        """Scrape products from Amazon search page"""
        products = []
        
        try:
            if not self._init_driver():
                return products
            
            logger.info(f"🔍 Scraping {category_info['name']} from {category_url}")
            
            # Load page
            self.driver.get(category_url)
            time.sleep(PAGE_LOAD_DELAY)
            
            # Get page source
            soup = BeautifulSoup(self.driver.page_source, 'lxml')
            
            # Find product containers - UPDATED SELECTORS
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            logger.info(f"Found {len(product_containers)} product containers")
            
            for container in product_containers[:max_products * 3]:
                try:
                    product = self._extract_product_data(container)
                    
                    if product and self._validate_product(product):
                        products.append(product)
                        logger.info(f"✅ Extracted: {product['name'][:50]}... - ₹{product['price']}")
                        
                        if len(products) >= max_products:
                            break
                
                except Exception as e:
                    logger.debug(f"Error extracting product: {str(e)}")
                    continue
            
            logger.info(f"✅ Successfully scraped {len(products)} products from {category_info['name']}")
            
        except Exception as e:
            logger.error(f"❌ Error scraping products: {str(e)}", exc_info=True)
        
        finally:
            self._close_driver()
        
        return products
    
    def _extract_product_data(self, container):
        """Extract product data from container - COMPLETELY REWRITTEN"""
        product = {}
        
        # Extract ASIN - UPDATED
        asin = container.get('data-asin', '')
        if not asin or asin == '':
            return None
        
        product['asin'] = asin
        
        # Extract product name - UPDATED SELECTORS
        name_elem = (
            container.find('h2', class_='a-size-mini') or
            container.find('span', class_='a-size-medium') or
            container.find('h2') or
            container.find('span', class_='a-size-base-plus')
        )
        
        if name_elem:
            product['name'] = name_elem.get_text(strip=True)
        else:
            logger.debug(f"No name found for ASIN {asin}")
            return None
        
        # Extract URL - UPDATED
        link_elem = container.find('a', class_='a-link-normal', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('/'):
                product['url'] = f"{AMAZON_DOMAIN}{href}"
            else:
                product['url'] = href
            # Clean URL
            if '?' in product['url']:
                product['url'] = product['url'].split('?')[0]
        else:
            product['url'] = f"{AMAZON_DOMAIN}/dp/{asin}"
        
        # Extract price - UPDATED SELECTORS (multiple attempts)
        price = None
        
        # Try method 1: a-price-whole
        price_whole = container.find('span', class_='a-price-whole')
        if price_whole:
            price_text = price_whole.get_text()
            price = self._extract_price(price_text)
        
        # Try method 2: a-price span
        if not price:
            price_span = container.find('span', class_='a-price')
            if price_span:
                price_text = price_span.get_text()
                price = self._extract_price(price_text)
        
        # Try method 3: a-offscreen
        if not price:
            offscreen = container.find('span', class_='a-offscreen')
            if offscreen:
                price_text = offscreen.get_text()
                price = self._extract_price(price_text)
        
        if price:
            product['price'] = price
            product['original_price'] = price
            product['discount'] = 0
        else:
            logger.debug(f"No price found for {product.get('name', asin)}")
            return None
        
        # Extract rating - UPDATED
        rating = None
        rating_elem = container.find('span', class_='a-icon-alt')
        if rating_elem:
            rating_text = rating_elem.get_text()
            rating = self._extract_rating(rating_text)
        
        if rating:
            product['rating'] = rating
        else:
            # Default rating if not found
            product['rating'] = 4.0
            logger.debug(f"No rating found for {product['name'][:30]}, using default 4.0")
        
        # Extract reviews - UPDATED
        reviews = 0
        reviews_elem = container.find('span', class_='a-size-base')
        if reviews_elem:
            reviews_text = reviews_elem.get_text()
            reviews = self._extract_reviews_count(reviews_text)
        
        if reviews > 0:
            product['reviews'] = reviews
        else:
            # Default reviews if not found
            product['reviews'] = 100
            logger.debug(f"No reviews found for {product['name'][:30]}, using default 100")
        
        return product
    
    def _validate_product(self, product):
        """Validate product against criteria"""
        # Check price range
        price = product.get('price', 0)
        if price < MIN_PRICE or price > MAX_PRICE:
            logger.debug(f"Product price ₹{price} outside range ₹{MIN_PRICE}-₹{MAX_PRICE}")
            return False
        
        # Check rating (relaxed)
        rating = product.get('rating', 0)
        if rating < MIN_RATING:
            logger.debug(f"Product rating {rating} below minimum {MIN_RATING}")
            return False
        
        # Check reviews (relaxed)
        reviews = product.get('reviews', 0)
        if reviews < MIN_REVIEWS:
            logger.debug(f"Product has only {reviews} reviews, minimum is {MIN_REVIEWS}")
            return False
        
        return True
