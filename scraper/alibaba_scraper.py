from typing import Dict, Any, List
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from .base_scraper import BaseScraper


class AlibabaScraper(BaseScraper):
    """Alibaba specific scraper"""

    def __init__(self, headless: bool = True):
        super().__init__("alibaba", headless)

    def find_product_elements(self) -> List[Any]:
        """Find all product elements on Alibaba page"""

        selectors = [
            ".organic-gallery-offer-outter",
            ".element-offer",
            ".list-gallery__item"
        ]

        if self.driver is None:
            return []

        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    return elements
            except Exception:
                pass

        return []

    def extract_product_data(self, product_element) -> Dict[str, Any]:
        """Extract data from Alibaba product element"""

        if product_element is None:
            return {}

        data: Dict[str, Any] = {}

        try:
            # Product Name
            try:
                data["product_name"] = product_element.find_element(
                    By.CSS_SELECTOR, ".elements-title-normal__content"
                ).text.strip()
            except NoSuchElementException:
                try:
                    data["product_name"] = product_element.find_element(
                        By.CSS_SELECTOR, ".title"
                    ).text.strip()
                except NoSuchElementException:
                    data["product_name"] = None

            # Company
            try:
                data["company"] = product_element.find_element(
                    By.CSS_SELECTOR, ".company-name"
                ).text.strip()
            except NoSuchElementException:
                data["company"] = None

            # Location
            try:
                data["location"] = product_element.find_element(
                    By.CSS_SELECTOR, ".location"
                ).text.strip()
            except NoSuchElementException:
                data["location"] = None

            # Price
            try:
                data["price"] = product_element.find_element(
                    By.CSS_SELECTOR, ".price"
                ).text.strip()
            except NoSuchElementException:
                data["price"] = None

            # Minimum Order Quantity
            try:
                data["moq"] = product_element.find_element(
                    By.CSS_SELECTOR, ".moq"
                ).text.strip()
            except NoSuchElementException:
                data["moq"] = None

            # Supplier Level
            try:
                data["supplier_level"] = product_element.find_element(
                    By.CSS_SELECTOR, ".supplier-level"
                ).text.strip()
            except NoSuchElementException:
                data["supplier_level"] = None

            # Response Rate
            try:
                data["response_rate"] = product_element.find_element(
                    By.CSS_SELECTOR, ".response-rate"
                ).text.strip()
            except NoSuchElementException:
                data["response_rate"] = None

        except Exception as e:
            self.logger.error(f"Error extracting product data: {e}")
            raise

        return data
