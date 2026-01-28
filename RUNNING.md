Project run instructions

Prerequisites
- Python 3.11
- Create and activate virtualenv, then install requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run lightweight crawler (requests-based) for IndiaMART:

```powershell
python run_crawler.py --platform indiamart --categories face-mask industrial-robots textile-machinery --max-pages 1
```

Run ETL to normalize scraped/processed CSVs:

```powershell
python etl.py
# (by default etl.py processes data/processed/sample.csv -> data/processed/sample_processed.csv)
```

Run EDA on processed data:

```powershell
python run_analysis.py --data data/processed/sample_processed.csv --output analysis_out/processed_run
```

Notes
- For JS-heavy pages use Selenium-based scrapers (`run_scraper.py`) — pass `--headless` or omit for visible browser.
- Respect robots.txt and site terms when running large crawls.
