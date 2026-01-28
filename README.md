# 🏢 B2B Marketplace Data Engineering Challenge

An end-to-end **Data Engineering pipeline** for collecting, cleaning, processing, and analyzing **B2B marketplace data** from platforms such as **IndiaMART** and **Alibaba**.

This project demonstrates real-world skills in **web scraping, ETL pipelines, and exploratory data analysis (EDA)** using Python, following **industry-standard data engineering practices**.

---

## 📌 Project Overview

The goal of this project is to design a **scalable, modular, and production-ready data pipeline** that:

- Scrapes product data from B2B marketplaces
- Cleans and normalizes raw data using ETL techniques
- Performs Exploratory Data Analysis (EDA)
- Generates insights through reports and visualizations

---

## 🗂 Project Structure

```text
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
