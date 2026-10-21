import logging

URL = "https://www.rightbiz.co.uk/"
SELECTOR_KEYWORD = "Restaurants"
LOCATION_KEYWORD = "Bristol"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s,%(message)s,%(levelname)s"
)
LOGGER = logging.getLogger("rightbiz_scraper")
