from unittest.mock import MagicMock
from scraper.alibaba_scraper import AlibabaScraper


def test_find_product_elements_fast():
    scraper = AlibabaScraper(headless=True)

    # Mock Selenium driver
    scraper.driver = MagicMock()
    scraper.driver.find_elements.return_value = [MagicMock(), MagicMock()]

    elements = scraper.find_product_elements()

    assert len(elements) == 2


def test_extract_product_data_fast():
    scraper = AlibabaScraper(headless=True)

    # Mock product element and its nested elements
    product = MagicMock()

    name_el = MagicMock()
    name_el.text = "Test Product"

    # Make find_element return name_el for the first call
    product.find_element.return_value = name_el

    data = scraper.extract_product_data(product)

    assert "product_name" in data
