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



# Slooze Data Engineering Challenge

A production-ready web scraping and data processing pipeline designed for extracting, cleaning, analyzing, and generating insights from B2B marketplaces like IndiaMART and Alibaba.

---

## ✨ Features

- Modular and reusable scraper architecture  
- Requests-based lightweight crawler  
- Selenium-based scraper for JavaScript-heavy pages  
- ETL pipeline for data cleaning and normalization  
- Automated EDA reports and visualizations  
- Command-line execution support  
- Production-ready structure with logging and configurations  

---

## ⚙️ Installation

### 1️⃣ Clone the Repository
```bash
git clone <repository_url>
cd slooze_data_challenge


# 🚀 Web Scraping & Data Pipeline Project

## 📋 Quick Setup Guide

### 2️⃣ Create & Activate Virtual Environment

```bash
# Create virtual environment
python -m venv .venv




# 🚀 How to Run the Project

## 🔹 Run Lightweight Crawler (Requests-based)
**Used for faster scraping of static pages (IndiaMART).**

```bash
python run_crawler.py \
  --platform indiamart \
  --categories face-mask industrial-robots textile-machinery \
  --max-pages 1

## 🔹 Run Full Scraper (Selenium-based)
Used for JavaScript-heavy websites (IndiaMART / Alibaba).
python run_scraper.py \
  --platform all \
  --max-pages 3 \
  --headless
##Run ETL Pipeline
python etl.py


--default behavior: data/processed/sample.csv → data/processed/sample_processed.csv
