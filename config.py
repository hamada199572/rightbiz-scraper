import logging

URL = "https://www.rightbiz.co.uk/"
SELECTOR_KEYWORD = "Restaurants"
LOCATION_KEYWORD = "Bristol"

MAX_LOAD_MORE_CLICKS = 30
MAX_LOAD_MORE_ERRORS = 3
LOAD_MORE_WAIT_SECONDS = 10

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
LOGGER = logging.getLogger("rightbiz_scraper")