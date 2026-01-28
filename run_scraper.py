import argparse
import pandas as pd
from scraper.indiamart_scraper import IndiaMartScraper
from scraper.alibaba_scraper import AlibabaScraper
from config.settings import ScraperConfig, DataPaths
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="B2B Marketplace Data Scraper")
    parser.add_argument("--platform", choices=["indiamart", "alibaba", "all"], 
                       default="indiamart", help="Platform to scrape")
    parser.add_argument("--category", type=str, help="Specific category to scrape")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--max-pages", type=int, default=3, help="Maximum pages to scrape per category")
    parser.add_argument("--output", type=str, help="Output file path")
    
    args = parser.parse_args()
    
    # Ensure directories exist
    DataPaths.ensure_directories()
    
    # Determine categories to scrape
    if args.category:
        categories = [args.category]
    else:
        categories = ScraperConfig.CATEGORIES[:3]  # Limit to 3 categories for demo
    
    all_data = []
    
    # Initialize scrapers based on platform
    scrapers = []
    if args.platform in ["indiamart", "all"]:
        scrapers.append(IndiaMartScraper(headless=args.headless))
    if args.platform in ["alibaba", "all"]:
        scrapers.append(AlibabaScraper(headless=args.headless))
    
    try:
        for scraper in scrapers:
            logger.info(f"Starting {scraper.platform} scraper...")
            
            for category in categories:
                logger.info(f"Scraping category: {category}")
                df = scraper.scrape_category(category, max_pages=args.max_pages)
                
                if not df.empty:
                    all_data.append(df)
                    logger.info(f"Scraped {len(df)} products from {category}")
                else:
                    logger.warning(f"No data scraped from {category}")
            
            scraper.close()
        
        # Combine all data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            
            # Save combined data
            if args.output:
                output_path = args.output
            else:
                timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"{DataPaths.PROCESSED_DATA_DIR}/combined_data_{timestamp}.csv"
            
            combined_df.to_csv(output_path, index=False)
            logger.info(f"Combined data saved to: {output_path}")
            
            # Print summary
            print("\n" + "="*60)
            print("SCRAPING SUMMARY")
            print("="*60)
            print(f"Total products scraped: {len(combined_df)}")
            print(f"Platforms: {combined_df['platform'].unique()}")
            print(f"Categories: {combined_df['category'].unique()}")
            print(f"Companies: {combined_df['company'].nunique()}")
            print(f"Locations: {combined_df['location'].nunique()}")
            print("="*60)
        else:
            logger.error("No data was scraped!")
            
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
    finally:
        # Ensure all scrapers are closed
        for scraper in scrapers:
            try:
                scraper.close()
            except:
                pass

if __name__ == "__main__":
    main()