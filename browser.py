import logging
from typing import Any
from seleniumbase import SB
from config import LOGGER

class BrowserManager:
    def __init__(self, headless: bool = False, guest: bool = True, logger: logging.Logger = LOGGER):
        self.headless = headless
        self.guest = guest
        self.context = None
        self.sb: Any | None = None
        self.logger = logger

    def __enter__(self):
        self.logger.info("Initializing browser session...")
        self.context = SB(uc=True, headless=self.headless, guest=self.guest)
        self.sb = self.context.__enter__()
        self.logger.info("Browser successfully opened.")
        return self.sb

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.logger.info("Closing browser session safely...")
        if self.context:
            self.context.__exit__(exc_type, exc_val, exc_tb)
        self.logger.info("Browser closed.")