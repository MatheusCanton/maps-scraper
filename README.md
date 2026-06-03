# Google Maps Scraper

A Python scraper that extracts business data from Google Maps search results — name, rating, review count, category, address, phone number, and website.

Built to solve a real problem: finding and listing competitors for a kids' party business in São Paulo. Evolved into a reusable tool for any local business research.

---

## What it collects

| Field | Description |
|---|---|
| `nome` | Business name |
| `avaliacao` | Star rating (e.g. 4.5) |
| `num_avaliacoes` | Number of reviews |
| `categoria` | Business category |
| `endereco` | Full address |
| `telefone` | Phone number |
| `site` | Website URL |
| `url` | Google Maps URL |

---

## Requirements

- Python 3.10+
- Google Chrome installed
- ChromeDriver matching your Chrome version ([download here](https://chromedriver.chromium.org/downloads))

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/maps-scraper.git
cd maps-scraper
pip install -r requirements.txt
```

---

## Usage

**Basic (opens Chrome, uses default query):**
```bash
python scraper.py
```

**Custom search query:**
```bash
python scraper.py --query "dentista São Paulo" --output dentistas.csv
```

**Headless mode (no browser window):**
```bash
python scraper.py --query "academia fitness Curitiba" --headless --output academias.csv
```

### Arguments

| Argument | Default | Description |
|---|---|---|
| `--query` | `buffet infantil São Paulo` | Search term |
| `--output` | `results.csv` | Output CSV filename |
| `--headless` | `False` | Run without opening a browser window |

---

## Output example

```
nome                         avaliacao  telefone          site
Buffet Kids Point             4.8        (11) 9999-0000    buffet.com.br
Buffet Villa Mar Kids         4.6        (11) 8888-1111    villamar.com.br
Buffet Infantil Aventura      4.7                          aventura.com.br
```

---

## How it works

1. Opens Google Maps with the given search query
2. Scrolls the results feed until no new places appear
3. Collects the URL of each place
4. Navigates to each place page and extracts all available fields
5. Deduplicates and saves to CSV

---

## Notes

- Google Maps is a JavaScript-heavy site, so Selenium is required (no simple `requests` approach works here).
- Execution time depends on the number of results (~1.2s per place to avoid rate limiting).
- Google Maps selectors can change over time — if the scraper stops working, the CSS selectors in `scrape_place()` likely need updating.
- This tool is intended for publicly available business data. Always check the target site's Terms of Service before scraping.

---

## Tech stack

- [Selenium](https://selenium-python.readthedocs.io/) — browser automation
- [Pandas](https://pandas.pydata.org/) — data handling and CSV export

---

## Author

Matheus Canton — Data Engineer  
[LinkedIn](https://www.linkedin.com/in/matheus-canton/)
