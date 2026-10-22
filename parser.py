import json
import os
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from config import LOGGER, URL


def clean_text(value):
    """Return a trimmed string; use an empty string for missing values."""
    return value.strip() if isinstance(value, str) else ""


def absolute_url(value):
    """Convert a relative listing URL to an absolute Rightbiz URL."""
    value = clean_text(value)
    return urljoin(URL, value) if value else ""


def save_to_jsonl(data, filename="rightbiz_results.jsonl"):
    """Atomically write UTF-8 JSONL output, including an empty result set."""
    target = Path(filename)
    temporary = target.with_name(f".{target.name}.tmp")

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with temporary.open("w", encoding="utf-8") as output_file:
            for item in data:
                output_file.write(json.dumps(item, ensure_ascii=False) + "\n")
        os.replace(temporary, target)
        if not data:
            LOGGER.warning("لم يتم العثور على سجلات؛ تم تحديث ملف النتائج الفارغ.")
        else:
            LOGGER.info("تم حفظ %s سجل في %s", len(data), target)
        return True
    except (OSError, TypeError, ValueError) as error:
        LOGGER.error("تعذر حفظ ملف النتائج: %s", error)
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def parse_standard_listings(sb):
    listings_data = []
    try:
        elements = sb.find_elements("li.content__body__item")
        LOGGER.info("تم العثور على %s إعلان قياسي.", len(elements))

        for element in elements:
            try:
                soup = BeautifulSoup(element.get_attribute("outerHTML"), "html.parser")
                li_tag = soup.find("li")
                if not li_tag:
                    continue

                title = clean_text(li_tag.get("data-title"))
                url = absolute_url(li_tag.get("data-url"))
                if not title and not url:
                    LOGGER.warning("تخطي إعلان قياسي بلا عنوان أو رابط.")
                    continue

                desc_elem = soup.find("p", class_="text-sm")
                listings_data.append({
                    "Category": "Standard",
                    "Title": title,
                    "Price": clean_text(li_tag.get("data-price")),
                    "Location": clean_text(li_tag.get("data-location")),
                    "Description": desc_elem.get_text(strip=True) if desc_elem else "",
                    "URL": url,
                })
            except Exception as item_error:
                LOGGER.warning("تخطي إعلان قياسي تالف: %s", item_error)
    except Exception as error:
        LOGGER.error("خطأ في محلل الإعلانات القياسية: %s", error)
    return listings_data


def parse_franchise_items(sb):
    franchise_data = []
    try:
        elements = sb.find_elements(".franchise-item")
        LOGGER.info("تم العثور على %s بطاقة فرانشايز.", len(elements))

        for element in elements:
            try:
                soup = BeautifulSoup(element.get_attribute("outerHTML"), "html.parser")
                title_elem = soup.find("a", class_="franchise-item-title")
                title = title_elem.get_text(strip=True) if title_elem else ""
                url = absolute_url(title_elem.get("href") if title_elem else "")
                if not title and not url:
                    LOGGER.warning("تخطي بطاقة فرانشايز بلا عنوان أو رابط.")
                    continue

                type_elem = soup.find("div", class_="franchise-item-type")
                investment_elem = soup.find("div", class_="franchise-item-info-item")
                desc_elem = soup.find("p", class_="franchise-item-description")
                franchise_data.append({
                    "Category": "Franchise",
                    "Title": clean_text(title),
                    "Type": type_elem.get_text(strip=True) if type_elem else "",
                    "Investment": investment_elem.get_text(strip=True) if investment_elem else "",
                    "Description": desc_elem.get_text(strip=True) if desc_elem else "",
                    "URL": url,
                })
            except Exception as item_error:
                LOGGER.warning("تخطي بطاقة فرانشايز تالفة: %s", item_error)
    except Exception as error:
        LOGGER.error("خطأ في محلل الفرانشايز: %s", error)
    return franchise_data


def parse_commercial_items(sb):
    commercial_data = []
    try:
        elements = sb.find_elements("a.commercial-item")
        LOGGER.info("تم العثور على %s إعلان تجاري.", len(elements))

        for element in elements:
            try:
                soup = BeautifulSoup(element.get_attribute("outerHTML"), "html.parser")
                comm_tag = soup.find("a", class_="commercial-item")
                title_elem = soup.find(class_="commercial-item-title")
                title = title_elem.get_text(strip=True) if title_elem else ""
                url = absolute_url(comm_tag.get("href") if comm_tag else "")
                if not title and not url:
                    LOGGER.warning("تخطي إعلان تجاري بلا عنوان أو رابط.")
                    continue

                loc_elem = soup.find(class_="location-item")
                price_elem = soup.find(class_="font-medium")
                desc_elem = soup.find("p", class_="text-sm")
                commercial_data.append({
                    "Category": "Commercial",
                    "Title": clean_text(title),
                    "Price": price_elem.get_text(strip=True) if price_elem else "",
                    "Location": loc_elem.get_text(strip=True) if loc_elem else "",
                    "Description": desc_elem.get_text(strip=True) if desc_elem else "",
                    "URL": url,
                })
            except Exception as item_error:
                LOGGER.warning("تخطي إعلان تجاري تالف: %s", item_error)
    except Exception as error:
        LOGGER.error("خطأ في محلل الإعلانات التجارية: %s", error)
    return commercial_data


def parser(sb):
    """Parse listing categories and remove duplicate listings."""
    LOGGER.info("بدء تحليل جميع فئات الإعلانات.")
    all_listings = (
        parse_standard_listings(sb)
        + parse_franchise_items(sb)
        + parse_commercial_items(sb)
    )

    unique_listings = []
    seen = set()
    for listing in all_listings:
        key = listing.get("URL") or (
            listing.get("Category", ""),
            listing.get("Title", ""),
            listing.get("Location", ""),
            listing.get("Investment", ""),
        )
        if key not in seen:
            seen.add(key)
            unique_listings.append(listing)

    LOGGER.info("تم استخراج %s إعلان فريد.", len(unique_listings))
    return unique_listings