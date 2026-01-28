B2B Marketplace Data Engineering Challenge
An end-to-end Data Engineering pipeline for collecting, cleaning, processing, and analyzing B2B marketplace data from platforms such as IndiaMART and Alibaba.
This project demonstrates real-world skills in web scraping, ETL, and exploratory data analysis using Python.

📌 Project Overview
The goal of this project is to design a scalable and modular pipeline that:

Scrapes product data from B2B marketplaces

Cleans and normalizes raw data using ETL

Performs Exploratory Data Analysis (EDA)

Generates insights through reports and visualizations

The implementation follows industry-standard data engineering practices.

🗂 Project Structure
text
slooze_data_challenge/
├── scraper/
│   ├── __init__.py
│   ├── base_scraper.py
│   ├── indiamart_scraper.py
│   ├── alibaba_scraper.py
│   └── utils.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── analysis/
│   ├── eda.py
│   └── visualizations.py
│
├── config/
│   └── settings.py
│
├── etl.py
├── run_crawler.py
├── run_scraper.py
├── run_analysis.py
├── requirements.txt
├── RUNNING.md
└── README.md
✨ Features
Modular and reusable scraper architecture

Requests-based lightweight crawler

Selenium-based scraper for JavaScript-heavy pages

ETL pipeline for data cleaning and normalization

Automated EDA reports and visualizations

Command-line execution support

Production-ready structure with logging and configs

⚙️ Installation
1️⃣ Clone the Repository
bash
git clone <repository-url>
cd slooze_data_challenge
2️⃣ Create & Activate Virtual Environment
bash
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
3️⃣ Install Dependencies
bash
pip install -r requirements.txt
🚀 How to Run the Project
🔹 Run Lightweight Crawler (Requests-based)
Used for faster scraping of static pages (IndiaMART).

bash
python run_crawler.py \
  --platform indiamart \
  --categories face-mask industrial-robots textile-machinery \
  --max-pages 1
📁 Output saved to: data/processed/

🔹 Run Full Scraper (Selenium-based)
Used for JavaScript-heavy websites (IndiaMART / Alibaba).

bash
python run_scraper.py \
  --platform all \
  --max-pages 3 \
  --headless
🔹 Run ETL Pipeline
Cleans and normalizes the scraped data.

bash
python etl.py
Default behavior:

data/processed/sample.csv → data/processed/sample_processed.csv

ETL Operations:

Price parsing and numeric conversion

Location normalization (city & state)

Column standardization

Duplicate removal

🔹 Run Exploratory Data Analysis (EDA)
bash
python run_analysis.py \
  --data data/processed/sample_processed.csv \
  --output analysis_out/processed_run
Generates:

EDA report (eda_report.json)

Visualizations (charts and plots)

📊 Outputs
Cleaned and normalized CSV datasets

Statistical summary reports

Visual insights by:

Product category

Company

Location

🧰 Tech Stack
Python 3.11

Data Processing: Pandas, NumPy

Web Scraping: Requests, BeautifulSoup, Selenium, WebDriver Manager

Visualization: Matplotlib, Seaborn, Plotly

Machine Learning: Scikit-learn

Utilities: Logging, Argparse, JSON

⚠️ Notes
Prefer requests-based crawler for speed

Use Selenium only for JS-heavy pages

Respect robots.txt and website terms of service

Limit pages to avoid IP blocking

Add delays between requests to be respectful to servers

🚧 Future Enhancements
Asynchronous scraping with aiohttp or Scrapy

Database integration (PostgreSQL / MongoDB)

Workflow orchestration (Apache Airflow / Prefect)

Cloud deployment (AWS S3, Lambda, Glue)

Advanced NLP-based product categorization

Real-time data streaming with Kafka

Dashboard with Streamlit or Dash

📈 Sample Insights
The pipeline can generate insights such as:

Most popular product categories

Price distribution across platforms

Geographic distribution of suppliers

Company size analysis based on product listings

Trend analysis over time (with historical data)

🤝 Contributing
Fork the repository

Create a feature branch (git checkout -b feature/amazing-feature)

Commit changes (git commit -m 'Add amazing feature')

Push to branch (git push origin feature/amazing-feature)

Open a Pull Request

📄 License
This project is for educational and portfolio purposes. Please respect the terms of service of websites you scrape.

👩‍💻 Author
Anusha Kothapalli
B.Tech Computer Science (Data Science)
Data Engineering & Machine Learning Enthusiast
