from typing import Dict, Any, List
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import re
from .base_scraper import BaseScraper

class IndiaMartScraper(BaseScraper):
    """IndiaMart specific scraper"""
    
    def __init__(self, headless: bool = True):
        super().__init__("indiamart", headless)
    
    def find_product_elements(self) -> List:
        """Find all product elements on IndiaMart page"""
        if not self.driver:
            return []

        try:
            return self.driver.find_elements(By.CLASS_NAME, "prd-wrap")
        except Exception:
            return []
    
    def extract_product_data(self, product_element) -> Dict[str, Any]:
        """Extract data from IndiaMart product element"""
        if product_element is None:
            return {}

        data = {}
        
        try:
            # Product Name
            try:
                name_element = product_element.find_element(By.TAG_NAME, "h3")
                data['product_name'] = name_element.text
            except NoSuchElementException:
                data['product_name'] = None
            
            # Company Name
            try:
                company_element = product_element.find_element(By.CLASS_NAME, "company-name")
                data['company'] = company_element.text
            except NoSuchElementException:
                try:
                    company_element = product_element.find_element(By.CLASS_NAME, "prd-company")
                    data['company'] = company_element.text
                except NoSuchElementException:
                    data['company'] = None
            
            # Location
            try:
                location_element = product_element.find_element(By.CLASS_NAME, "newLocationUi")
                data['location'] = location_element.text
            except NoSuchElementException:
                try:
                    location_element = product_element.find_element(By.CLASS_NAME, "prd-loc")
                    data['location'] = location_element.text
                except NoSuchElementException:
                    data['location'] = None
            
            # Price (if available)
            try:
                price_element = product_element.find_element(By.CLASS_NAME, "prd-price")
                data['price'] = price_element.text
            except NoSuchElementException:
                data['price'] = None
            
            # Rating (if available)
            try:
                rating_element = product_element.find_element(By.CLASS_NAME, "rating-stars")
                data['rating'] = rating_element.get_attribute("title")
            except NoSuchElementException:
                data['rating'] = None
            
            # Minimum Order Quantity (if available)
            try:
                moq_element = product_element.find_element(By.CLASS_NAME, "prd-moq")
                data['moq'] = moq_element.text
            except NoSuchElementException:
                data['moq'] = None
            
            # Description (if available)
            try:
                desc_element = product_element.find_element(By.CLASS_NAME, "prd-desc")
                data['description'] = desc_element.text[:200]  # Limit description length
            except NoSuchElementException:
                data['description'] = None
            
            # Extract keywords from product name
            if data['product_name']:
                keywords = re.findall(r'\b[a-zA-Z]{3,}\b', data['product_name'].lower())
                data['keywords'] = ', '.join(set(keywords[:5]))  # Top 5 unique keywords
            
        except Exception as e:
            self.logger.error(f"Error extracting product data: {e}")
            raise
        
        return data