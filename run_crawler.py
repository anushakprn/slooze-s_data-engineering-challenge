"""Runner to orchestrate lightweight crawlers and save combined output."""
import argparse
import pandas as pd
from scraper.indiamart_requests import IndiaMartRequestsScraper
from config.settings import ScraperConfig, DataPaths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=["indiamart"], default="indiamart")
    parser.add_argument("--categories", nargs='+', default=ScraperConfig.CATEGORIES[:3])
    parser.add_argument("--max-pages", type=int, default=1)
    args = parser.parse_args()

    DataPaths.ensure_directories()

    frames = []
    if args.platform == 'indiamart':
        scraper = IndiaMartRequestsScraper()
        for c in args.categories:
            print(f"Running crawler for category: {c}")
            df = scraper.scrape_category(c, max_pages=args.max_pages)
            if not df.empty:
                frames.append(df)

    if frames:
        combined = pd.concat(frames, ignore_index=True)
        out = f"{DataPaths.PROCESSED_DATA_DIR}/crawled_{args.platform}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
        combined.to_csv(out, index=False, encoding='utf-8-sig')
        print(f"Crawled data saved to: {out}")
    else:
        print("No data crawled.")


if __name__ == '__main__':
    main()
