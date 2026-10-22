# 🚀 RightBiz Hybrid Web Scraper

A high-performance, production-grade web scraper built with **Python**, **SeleniumBase (UC Mode)**, and **BeautifulSoup**. Designed for robust anti-bot evasion, automated browser navigation, and rapid in-memory parsing.

---

## 🏗️ Architecture & How It Works

- **SeleniumBase (Automation & Navigation Layer):** Handles browser lifecycle (`BrowserManager`), undetected chromedriver mode (`uc=True`), cookie consent banners, automated search input submission, and resilient infinite scrolling / "See More" clicks to retrieve raw card HTML (`outerHTML`).
- **BeautifulSoup (In-RAM Parsing Layer):** Takes the raw HTML strings captured by SeleniumBase and processes them instantly in memory (RAM) to extract clean structured fields across multiple listing categories (Standard, Franchise, and Commercial).
- **Data Protection:** Implements atomic file writing in **JSONL** format to guarantee data integrity and prevent corruption during export.

---

## 📂 Project Structure

```text
seleniumbase/
│
├── venv/                 # Isolated Python virtual environment
├── browser.py            # Context manager for SeleniumBase browser sessions
├── config.py             # Centralized configuration (URLs, keywords, logger)
├── parser.py             # BeautifulSoup multi-category parsers & atomic JSONL saver
├── go_search.py          # Main application entry point & workflow manager
└── rightbiz_results.jsonl # Output data file generated after execution
