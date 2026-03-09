"""
Gemini API client for LLM operations
"""

import time
import re
from google import genai
from google.genai import types
from config.settings import (
    GEMINI_API_KEY, GEMINI_MODEL, CAPTION_TEMPERATURE,
    VALIDATION_TEMPERATURE, MAX_OUTPUT_TOKENS, MAX_RETRIES, RETRY_DELAY
)
from llm.prompts import get_caption_prompt, get_validation_prompt, get_product_filter_prompt
from utils.logger import setup_logger

logger = setup_logger(__name__)


class GeminiClient:
    """Wrapper for Gemini API operations"""
    
    def __init__(self):
        """Initialize Gemini client"""
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        logger.info("✅ Gemini API client initialized")
    
    def _call_api(self, prompt, temperature=0.7, max_retries=MAX_RETRIES):
        """
        Make API call with retry logic
        
        Args:
            prompt: Prompt text
            temperature: Temperature setting
            max_retries: Maximum number of retries
            
        Returns:
            str: API response text
        """
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        max_output_tokens=MAX_OUTPUT_TOKENS,
                        top_p=0.95,
                        top_k=40
                    )
                )
                
                return response.text.strip()
                
            except Exception as e:
                logger.warning(f"API call attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error(f"❌ API call failed after {max_retries} attempts")
                    raise
    
    def filter_product(self, product, category_info):
        """
        Quick filter to check if product is worth processing
        
        Args:
            product: Product dictionary
            category_info: Category information
            
        Returns:
            bool: True if product should be processed
        """
        try:
            prompt = get_product_filter_prompt(product, category_info)
            response = self._call_api(prompt, temperature=0.2)
            
            decision = response.upper().strip()
            accepted = "ACCEPT" in decision
            
            logger.info(f"Product filter: {'✅ ACCEPT' if accepted else '❌ REJECT'} - {product.get('name', '')[:50]}")
            return accepted
            
        except Exception as e:
            logger.error(f"Error in product filtering: {str(e)}")
            return True  # Default to accepting if filtering fails
    
    def generate_caption(self, product, category_info):
        """
        Generate caption for product
        
        Args:
            product: Product dictionary
            category_info: Category information
            
        Returns:
            str: Generated caption
        """
        try:
            prompt = get_caption_prompt(product, category_info)
            caption = self._call_api(prompt, temperature=CAPTION_TEMPERATURE)
            
            # Clean up caption
            caption = caption.strip().strip('"').strip("'")
            
            logger.info(f"✅ Caption generated for: {product.get('name', '')[:50]}")
            return caption
            
        except Exception as e:
            logger.error(f"❌ Error generating caption: {str(e)}")
            return f"Check out this amazing {product.get('name', 'product')} at a great price! 🛍️"
    
    def validate_product_and_caption(self, product, caption):
        """
        Validate product quality and caption
        
        Args:
            product: Product dictionary
            caption: Generated caption
            
        Returns:
            dict: Validation results with score, reason, and approval
        """
        try:
            prompt = get_validation_prompt(product, caption)
            response = self._call_api(prompt, temperature=VALIDATION_TEMPERATURE)
            
            # Parse response
            score_match = re.search(r'SCORE:\s*([\d.]+)', response, re.IGNORECASE)
            reason_match = re.search(r'REASON:\s*(.+?)(?=APPROVED:|$)', response, re.IGNORECASE | re.DOTALL)
            approved_match = re.search(r'APPROVED:\s*(YES|NO)', response, re.IGNORECASE)
            
            score = float(score_match.group(1)) if score_match else 5.0
            reason = reason_match.group(1).strip() if reason_match else "No reason provided"
            approved = approved_match.group(1).upper() == "YES" if approved_match else False
            
            result = {
                "score": score,
                "reason": reason,
                "approved": approved
            }
            
            logger.info(f"Validation: Score={score}/10, Approved={'✅ YES' if approved else '❌ NO'}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in validation: {str(e)}")
            return {
                "score": 5.0,
                "reason": f"Validation error: {str(e)}",
                "approved": False
            }
