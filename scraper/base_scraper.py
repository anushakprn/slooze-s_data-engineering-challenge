import time
import random
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from fake_useragent import UserAgent
import pandas as pd
from tqdm import tqdm
import json

from config.settings import ScraperConfig, DataPaths

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"{DataPaths.LOGS_DIR}/scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self, platform: str, headless: bool = True):
        self.platform = platform
        self.driver = None  # type: Optional[webdriver.Chrome]
        self.logger = logger
        self.ua = UserAgent()
        self._headless = headless
        DataPaths.ensure_directories()

    def ensure_driver(self):
        """Ensure the webdriver is initialized (lazy init)."""
        if not self.driver:
            self.setup_driver(self._headless)
        
    def setup_driver(self, headless: bool = True):
        """Setup Chrome driver with anti-detection measures"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument("--headless")
        
        # Anti-detection measures
        chrome_options.add_argument(f"user-agent={self.ua.random}")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Performance and stability
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        
        # Disable images for faster loading
        prefs = {"profile.managed_default_content_settings.images": 2}
        chrome_options.add_experimental_option("prefs", prefs)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

        # Execute CDP commands to avoid detection (guarded for compatibility)
        try:
            if hasattr(self.driver, 'execute_cdp_cmd'):
                self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                    "userAgent": self.ua.random,
                    "platform": "Windows"
                })
        except Exception:
            # Non-fatal: continue without CDP tweak
            self.logger.debug("execute_cdp_cmd not available or failed; skipping CDP user-agent override")
        
    def respectful_delay(self):
        """Add random delay to avoid rate limiting"""
        delay = ScraperConfig.REQUEST_DELAY
        if ScraperConfig.RANDOM_DELAY:
            delay += random.uniform(0, 1.5)
        time.sleep(delay)
        
    @abstractmethod
    def extract_product_data(self, product_element) -> Dict[str, Any]:
        """Extract data from a single product element"""
        pass
    
    @abstractmethod
    def find_product_elements(self) -> List[Any]:
        """Find all product elements on page"""
        pass
    
    def scrape_category(self, category: str, max_pages: Optional[int] = None) -> pd.DataFrame:
        """Scrape a specific category"""
        if max_pages is None:
            max_pages = ScraperConfig.MAX_PAGES
        # Initialize driver lazily
        try:
            self.ensure_driver()
            # Help type-checkers: ensure driver is not None below
            assert self.driver is not None
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            return pd.DataFrame()
            
        url = ScraperConfig.get_category_url(self.platform, category)
        if not url:
            logger.error(f"No URL found for platform {self.platform} and category {category}")
            return pd.DataFrame()
            
        logger.info(f"Scraping {category} from {self.platform}")
        all_products = []
        
        try:
            for page in range(1, max_pages + 1):
                page_url = f"{url}?page={page}" if page > 1 else url
                logger.info(f"Processing page {page}: {page_url}")

                try:
                    self.driver.get(page_url)
                    self.respectful_delay()

                    # Scroll to load dynamic content
                    self.scroll_page()

                    # Wait for products to load
                    WebDriverWait(self.driver, ScraperConfig.PAGE_LOAD_TIMEOUT).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "prd-wrap"))
                    )

                    product_elements = self.find_product_elements()
                    logger.info(f"Found {len(product_elements)} products on page {page}")

                    for element in tqdm(product_elements, desc=f"Page {page}"):
                        try:
                            product_data = self.extract_product_data(element)
                            product_data.update({
                                'category': category,
                                'platform': self.platform,
                                'scraped_at': pd.Timestamp.now()
                            })
                            all_products.append(product_data)
                        except Exception as e:
                            logger.warning(f"Error extracting product: {e}")
                            continue

                except TimeoutException:
                    logger.warning(f"Timeout on page {page}")
                    break
                except Exception as e:
                    logger.error(f"Error on page {page}: {e}")
                    break
                    
        except Exception as e:
            logger.error(f"Error scraping category {category}: {e}")
        finally:
            self.save_data(all_products, category)
            
        return pd.DataFrame(all_products)
    
    def scroll_page(self):
        """Scroll page to load dynamic content"""
        if not self.driver:
            return

        try:
            last_height = self.driver.execute_script("return document.body.scrollHeight")
        except Exception:
            return

        while True:
            try:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            except Exception:
                break

            time.sleep(ScraperConfig.SCROLL_PAUSE_TIME)

            try:
                new_height = self.driver.execute_script("return document.body.scrollHeight")
            except Exception:
                break

            if new_height == last_height:
                break
            last_height = new_height
            
    def save_data(self, data: List[Dict], category: str):
        """Save scraped data to file"""
        if not data:
            logger.warning(f"No data to save for category {category}")
            return
            
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.platform}_{category}_{timestamp}"
        
        df = pd.DataFrame(data)
        
        # Save raw data
        if ScraperConfig.SAVE_RAW_DATA:
            raw_path = f"{DataPaths.RAW_DATA_DIR}/{filename}.{ScraperConfig.OUTPUT_FORMAT}"
            if ScraperConfig.OUTPUT_FORMAT == "csv":
                df.to_csv(raw_path, index=False, encoding='utf-8-sig')
            elif ScraperConfig.OUTPUT_FORMAT == "json":
                df.to_json(raw_path, orient='records', indent=2)
            logger.info(f"Raw data saved to {raw_path}")
        
        # Save processed data
        if ScraperConfig.SAVE_PROCESSED_DATA:
            processed_df = self.process_data(df)
            processed_path = f"{DataPaths.PROCESSED_DATA_DIR}/{filename}_processed.{ScraperConfig.OUTPUT_FORMAT}"
            if ScraperConfig.OUTPUT_FORMAT == "csv":
                processed_df.to_csv(processed_path, index=False, encoding='utf-8-sig')
            elif ScraperConfig.OUTPUT_FORMAT == "json":
                processed_df.to_json(processed_path, orient='records', indent=2)
            logger.info(f"Processed data saved to {processed_path}")
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process and clean the scraped data"""
        processed_df = df.copy()
        
        # Remove duplicates
        processed_df = processed_df.drop_duplicates(subset=['product_name', 'company', 'location'])
        
        # Clean text fields
        text_columns = ['product_name', 'company', 'location', 'description']
        for col in text_columns:
            if col in processed_df.columns:
                processed_df[col] = processed_df[col].str.strip().str.replace(r'\s+', ' ', regex=True)
        
        # Extract price if available
        if 'price' in processed_df.columns:
            processed_df['price_numeric'] = processed_df['price'].str.extract(r'(\d+[\.,]?\d*)')[0]
            processed_df['price_numeric'] = pd.to_numeric(processed_df['price_numeric'].str.replace(',', ''), errors='coerce')
        
        # Extract location details
        if 'location' in processed_df.columns:
            processed_df['city'] = processed_df['location'].str.split(',').str[0]
            processed_df['state'] = processed_df['location'].str.split(',').str[1]
        
        return processed_df
    
    def close(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")