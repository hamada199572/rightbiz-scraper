import json
from bs4 import BeautifulSoup
from config import LOGGER

# ==========================================
# 1. دالة الحفظ المستقلة (Data Protection)
# ==========================================
def save_to_jsonl(data, filename="rightbiz_results.jsonl"):
    """
    دالة مستقلة لحفظ البيانات بصيغة JSONL مع معالجة أخطاء الإدخال/الإخراج
    """
    if not data:
        LOGGER.warning("القائمة فارغة، لا توجد بيانات للحفظ.")
        return False
        
    try:
        with open(filename, "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        LOGGER.info(f"تم بنجاح حفظ {len(data)} سجل في الملف {filename}")
        return True
    except Exception as io_err:
        LOGGER.error(f"خطأ أثناء الكتابة وحفظ الملف المحلي: {io_err}")
        return False


# ==========================================
# 2. محلل النوع الأول: الإعلانات القياسية (Listings)
# ==========================================
def parse_standard_listings(sb):
    """
    يستخرج البيانات التي تعتمد على سمات الـ data-* في عناصر الـ li
    """
    listings_data = []
    try:
        elements = sb.find_elements("li.content__body__item")
        LOGGER.info(f"تم العثور على {len(elements)} عنصر قياسي.")
        
        for el in elements:
            try:
                card_html = el.get_attribute("outerHTML")
                soup = BeautifulSoup(card_html, "html.parser")
                
                li_tag = soup.find("li")
                title = li_tag.get("data-title") if li_tag else ""
                price = li_tag.get("data-price") if li_tag else ""
                location = li_tag.get("data-location") if li_tag else ""
                url = li_tag.get("data-url") if li_tag else ""
                
                desc_elem = soup.find("p", class_="text-sm")
                description = desc_elem.get_text(strip=True) if desc_elem else ""
                
                listings_data.append({
                    "Category": "Standard",
                    "Title": title,
                    "Price": price,
                    "Location": location,
                    "Description": description,
                    "URL": url
                })
            except Exception as item_err:
                LOGGER.warning(f"تخطي عنصر قياسي تالف: {item_err}")
                continue
    except Exception as e:
        LOGGER.error(f"خطأ في محلل الإعلانات القياسية: {e}")
        
    return listings_data


# ==========================================
# 3. محلل النوع الثاني: بطاقات الفرانشايز (Franchise)
# ==========================================
def parse_franchise_items(sb):
    """
    يستخرج بيانات الفرانشايز عبر الفحص الداخلي لمحددات الـ franchise-item
    """
    franchise_data = []
    try:
        elements = sb.find_elements(".franchise-item")
        LOGGER.info(f"تم العثور على {len(elements)} بطاقة فرانشايز.")
        
        for el in elements:
            try:
                card_html = el.get_attribute("outerHTML")
                soup = BeautifulSoup(card_html, "html.parser")
                
                title_elem = soup.find("a", class_="franchise-item-title")
                title = title_elem.get_text(strip=True) if title_elem else ""
                link = title_elem.get("href") if title_elem else ""
                
                type_elem = soup.find("div", class_="franchise-item-type")
                f_type = type_elem.get_text(strip=True) if type_elem else ""
                
                inv_elem = soup.find("div", class_="franchise-item-info-item")
                investment = inv_elem.get_text(strip=True) if inv_elem else ""
                
                desc_elem = soup.find("p", class_="franchise-item-description")
                description = desc_elem.get_text(strip=True) if desc_elem else ""
                
                franchise_data.append({
                    "Category": "Franchise",
                    "Title": title,
                    "Type": f_type,
                    "Investment": investment,
                    "Description": description,
                    "URL": link
                })
            except Exception as item_err:
                LOGGER.warning(f"تخطي بطاقة فرانشايز تالفة: {item_err}")
                continue
    except Exception as e:
        LOGGER.error(f"خطأ في محلل الفرانشايز: {e}")
        
    return franchise_data


# ==========================================
# 4. محلل النوع الثالث: البطاقات التجارية (Commercial Items)
# ==========================================
def parse_commercial_items(sb):
    """
    يستخرج بيانات الإعلانات التجارية (العقارات/المطاعم) بناءً على الهيكل الجديد
    """
    commercial_data = []
    try:
        elements = sb.find_elements("a.commercial-item")
        LOGGER.info(f"تم العثور على {len(elements)} إعلان تجاري.")
        
        for el in elements:
            try:
                card_html = el.get_attribute("outerHTML")
                soup = BeautifulSoup(card_html, "html.parser")
                
                comm_tag = soup.find("a", class_="commercial-item")
                url = comm_tag.get("href") if comm_tag else ""
                
                title_elem = soup.find(class_="commercial-item-title")
                title = title_elem.get_text(strip=True) if title_elem else ""
                
                loc_elem = soup.find(class_="location-item")
                location = loc_elem.get_text(strip=True) if loc_elem else ""
                
                price_elem = soup.find(class_="font-medium")
                price = price_elem.get_text(strip=True) if price_elem else ""
                
                desc_elem = soup.find("p", class_="text-sm")
                description = desc_elem.get_text(strip=True) if desc_elem else ""
                
                commercial_data.append({
                    "Category": "Commercial",
                    "Title": title,
                    "Price": price,
                    "Location": location,
                    "Description": description,
                    "URL": url
                })
            except Exception as item_err:
                LOGGER.warning(f"تخطي عنصر تجاري تالف: {item_err}")
                continue
    except Exception as e:
        LOGGER.error(f"خطأ في محلل الإعلانات التجارية: {e}")
        
    return commercial_data


def parser(sb):
    """
    يجمع نتائج جميع محللات البطاقات ويعيدها إلى ملف التشغيل.
    """
    LOGGER.info("Parsing all listing categories.")
    extracted_data = (
        parse_standard_listings(sb)
        + parse_franchise_items(sb)
        + parse_commercial_items(sb)
    )
    LOGGER.info("Parsed %s listings in total.", len(extracted_data))
    return extracted_data