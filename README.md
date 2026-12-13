# RightBiz Listing Scraper

## Client overview

This tool automates a RightBiz search and collects business listings into a structured file. It is intended to reduce repetitive browsing and make search results easier to review or process in another system.

## The problem

Collecting listings manually takes time, and search results may include several listing formats, additional results loaded only after interaction, and repeated entries. Those differences make it difficult to gather consistent data in one place.

## The solution

The script opens RightBiz in a controlled Chrome session, enters the configured sector and location, and visits the results page. It handles common cookie and alert pop-ups, then loads additional results while they remain available. It extracts standard business, franchise, and commercial listing cards, normalizes listing links, removes duplicates, and writes one JSON object per line to `rightbiz_results.jsonl`.

The output includes fields available on each listing card, such as category, title, price or investment, location, description, and URL. Some fields can be empty when RightBiz does not provide them for a particular listing type.

## Challenges addressed

- **Different listing layouts:** Standard, franchise, and commercial listings use different page structures. The parser handles each format separately.
- **Results loaded on demand:** More listings appear after pressing **See More**. The scraper waits for the listing count to increase and stops when the button disappears, no new results arrive, or configured safety limits are reached.
- **Pop-ups and consent prompts:** The browser flow attempts to dismiss the cookie banner and common listing alert prompt so they do not block the search.
- **Duplicate and incomplete data:** Results are deduplicated by URL, with a fallback key when a URL is unavailable. Missing text values are saved as empty strings, and unusable cards without a title and URL are skipped.
- **Safer output writing:** Results are first written to a temporary file and then moved into place, reducing the chance of leaving a partially written output file.
- **Site changes and access prompts:** The automation relies on RightBiz page selectors and the site layout. If these change, the selectors may need updating. CAPTCHA handling is attempted through SeleniumBase, but successful resolution is not guaranteed; a prompt may require manual attention.

## Requirements

- Python 3
- Google Chrome
- Internet access to RightBiz
- Dependencies listed in `requirements.txt`

Install the dependencies once from the project folder:

```powershell
python -m pip install -r requirements.txt
```

## Configure and run

Set `SELECTOR_KEYWORD` and `LOCATION_KEYWORD` in `config.py` to choose the search sector and location. The same file sets the maximum number of **See More** clicks, the consecutive-error limit, and the wait time for new results.

Run the scraper with this single command from the project folder:

```powershell
python go_search.py
```

The browser opens in a visible window. When collection finishes, the script saves `rightbiz_results.jsonl` in the project folder and waits for Enter before closing. Each output line is a standalone JSON record. A new run replaces the previous results file, including when no listings are found.

## Screenshots

The script saves screenshots during each run in a timestamped folder under `screenshots/`. These sample images show the browser and results during a run:

![RightBiz page after launch](docs/screenshots/homepage.png)

![RightBiz search results](docs/screenshots/search-results.png)

![Additional listings after loading more results](docs/screenshots/additional-results.png)

## Project files

- `go_search.py` — coordinates the search, result loading, parsing, and save operation.
- `browser.py` — manages the SeleniumBase browser session.
- `parser.py` — extracts listing data, removes duplicates, and writes JSONL output.
- `config.py` — holds the search terms and loading limits.
- `requirements.txt` — lists Python dependencies.
