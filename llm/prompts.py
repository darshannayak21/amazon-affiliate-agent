"""
LLM prompts for caption generation and quality validation
"""

from config.settings import VALIDATION_CRITERIA


def get_caption_prompt(product, category_info):
    """
    Generate prompt for caption creation
    
    Args:
        product: Product dictionary with details
        category_info: Category information
        
    Returns:
        str: Formatted prompt
    """
    prompt = f"""You are an expert social media marketer specializing in Amazon affiliate marketing.

Create an engaging, persuasive product caption for the following product:

**Product Details:**
- Name: {product.get('name', 'N/A')}
- Category: {category_info.get('name', 'N/A')}
- Price: ₹{product.get('price', 'N/A')}
- Original Price: ₹{product.get('original_price', 'N/A')}
- Discount: {product.get('discount', '0')}%
- Rating: {product.get('rating', 'N/A')} stars ({product.get('reviews', 0)} reviews)

**Target Audience:** {category_info.get('description', 'General audience')}

**Requirements:**
- Length: 50-280 characters (Twitter/Instagram friendly)
- Include a benefit-focused hook
- Mention the discount/value proposition
- Add a subtle call-to-action
- Use 1-2 relevant emojis naturally
- Sound authentic, not salesy
- Focus on solving a problem or fulfilling a need

**Caption Style:** Conversational, enthusiastic, helpful

Generate ONLY the caption text, no explanations or extra text.
"""
    return prompt


def get_validation_prompt(product, caption):
    """
    Generate prompt for quality validation
    
    Args:
        product: Product dictionary
        caption: Generated caption
        
    Returns:
        str: Formatted prompt
    """
    prompt = f"""You are a quality control specialist for affiliate marketing content.

Evaluate the following product and its caption:

**Product:**
- Name: {product.get('name', 'N/A')}
- Price: ₹{product.get('price', 'N/A')}
- Rating: {product.get('rating', 'N/A')} stars
- Reviews: {product.get('reviews', 0)}

**Generated Caption:**
"{caption}"

**Validation Criteria:**
1. Product Quality: Is this a good product based on ratings and reviews?
2. Price Value: Is the price reasonable for this product category?
3. Caption Quality: Is the caption engaging, clear, and persuasive?
4. Relevance: Does the caption accurately represent the product?
5. Authenticity: Does it sound natural and trustworthy?

**Scoring Instructions:**
- Rate the overall quality from 1-10 (10 being excellent)
- Consider if you would personally recommend this product
- Check if caption meets {VALIDATION_CRITERIA['min_caption_length']}-{VALIDATION_CRITERIA['max_caption_length']} character limit
- Ensure no misleading claims

**Response Format:**
Provide your response in exactly this format:
SCORE: [number from 1-10]
REASON: [brief 1-2 sentence explanation]
APPROVED: [YES or NO]

Example:
SCORE: 8.5
REASON: High-rated product with good reviews and persuasive caption that highlights key benefits.
APPROVED: YES
"""
    return prompt


def get_product_filter_prompt(product, category_info):
    """
    Generate prompt for initial product filtering
    
    Args:
        product: Product dictionary
        category_info: Category information
        
    Returns:
        str: Formatted prompt
    """
    prompt = f"""You are a product quality analyst for affiliate marketing.

Quickly evaluate if this product is worth promoting:

**Product:**
- Name: {product.get('name', 'N/A')}
- Category: {category_info.get('name', 'N/A')}
- Price: ₹{product.get('price', 'N/A')}
- Rating: {product.get('rating', 'N/A')} stars
- Reviews: {product.get('reviews', 0)}

**Category Focus:** {category_info.get('description', '')}

**Check:**
1. Is this relevant to the category?
2. Is it genuinely useful?
3. Does it have good ratings/reviews?
4. Is the price reasonable?

Answer with ONLY one word: ACCEPT or REJECT
"""
    return prompt
