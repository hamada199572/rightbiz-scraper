from datetime import datetime
from pathlib import Path

from browser import BrowserManager
from config import (
    LOAD_MORE_WAIT_SECONDS,
    LOCATION_KEYWORD,
    LOGGER,
    MAX_LOAD_MORE_CLICKS,
    MAX_LOAD_MORE_ERRORS,
    SELECTOR_KEYWORD,
    URL,
)
from excel_export import save_to_xlsx
from parser import parser, save_to_jsonl


def save_screenshot(sb, screenshot_dir, filename):
    screenshot_path = screenshot_dir / filename
    try:
        sb.save_screenshot(filename, folder=str(screenshot_dir))
    except Exception:
        LOGGER.exception("تعذر حفظ لقطة الشاشة: %s", screenshot_path)
    else:
        LOGGER.info("تم حفظ لقطة الشاشة: %s", screenshot_path)


if __name__ == "__main__":
    screenshot_dir = Path("screenshots") / datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    with BrowserManager(headless=False, guest=False) as sb:
        LOGGER.info("Initializing browser session...")
        sb.open(URL)

        # حل الكابتشا إن وجدت
        sb.solve_captcha()
        save_screenshot(sb, screenshot_dir, "00-search-form.png")
        sb.sleep(2)

        LOGGER.info("التفاعل السريع مع بانر الكوكيز...")
        try:
            sb.click_if_visible("button#onetrust-accept-btn-handler")
        except Exception:
            pass

        LOGGER.info("التفاعل السريع مع نافذة التفضيلات داخل iframe...")
        try:
            sb.switch_to_frame("iframe")
            sb.click_if_visible(".iub-cmp-enable-btn")
            sb.switch_to_default_content()
        except Exception:
            sb.switch_to_default_content()

        save_screenshot(sb, screenshot_dir, "01-homepage.png")

        LOGGER.info("البدء بخطوات البحث...")
        sb.sleep(1)

        LOGGER.info("إدخال القطاع...")
        sb.wait_for_element_visible("#sector-input", timeout=20)
        sb.click("#sector-input")
        sb.type("#sector-input", SELECTOR_KEYWORD.lower())
        sb.send_keys("#sector-input", "\n")
        sb.sleep(1)

        LOGGER.info("إدخال الموقع...")
        sb.wait_for_element_visible("#location-input", timeout=20)
        sb.click("#location-input")
        sb.type("#location-input", LOCATION_KEYWORD.lower())
        sb.sleep(1)

        save_screenshot(sb, screenshot_dir, "02-search-form.png")

        LOGGER.info("النقر على زر البحث...")
        sb.wait_for_element_visible("#ga4_homepage_search_businesses_button", timeout=20)
        sb.click("#ga4_homepage_search_businesses_button")
        LOGGER.info("تم الانتقال لصفحة النتائج.")
        sb.sleep(3)
        save_screenshot(sb, screenshot_dir, "03-search-results.png")

        LOGGER.info("تحميل النتائج الإضافية...")
        click_count = 0
        consecutive_errors = 0
        combined_selector = "li.content__body__item, .franchise-item, a.commercial-item"

        while (
            click_count < MAX_LOAD_MORE_CLICKS
            and consecutive_errors < MAX_LOAD_MORE_ERRORS
        ):
            try:
                # التعامل الفعال مع نافذة التنبيهات المنبثقة عبر الكلاس الفريد لزر الإغلاق
                try:
                    if sb.is_element_visible("a.listing-alert-popup-no-thanks"):
                        LOGGER.info("تم رصد نافذة التنبيهات المنبثقة، جاري النقر على زر (No thanks)...")
                        sb.click("a.listing-alert-popup-no-thanks")
                        LOGGER.info("تم إغلاق النافذة المنبثقة بنجاح واستكمال العمل.")
                        sb.sleep(1)
                except Exception as popup_err:
                    LOGGER.debug(f"ملاحظة بخصوص النافذة المنبثقة: {popup_err}")
                # التحقق أولاً من وجود زر See More وظهوره قبل إجراء أي سكرول
                if not sb.is_element_present("#load-more") or not sb.is_element_visible("#load-more"):
                    LOGGER.info("زر See More غير موجود أو غير ظاهر؛ انتهى التحميل.")
                    break

                current_count = len(sb.find_elements(combined_selector))
                LOGGER.info("عدد الإعلانات المكتشفة حاليًا: %s", current_count)

                sb.scroll_to("#load-more")
                sb.sleep(1)

                LOGGER.info("النقر على See More (%s/%s)...", click_count + 1, MAX_LOAD_MORE_CLICKS)
                sb.js_click("#load-more")
                click_count += 1

                new_count = current_count
                for _ in range(LOAD_MORE_WAIT_SECONDS):
                    sb.sleep(1)
                    new_count = len(sb.find_elements(combined_selector))
                    if new_count > current_count:
                        break
                    if not sb.is_element_present("#load-more") or not sb.is_element_visible("#load-more"):
                        break

                if new_count <= current_count:
                    LOGGER.info("لم تظهر إعلانات جديدة بعد الانتظار؛ انتهى التحميل.")
                    break

                save_screenshot(
                    sb,
                    screenshot_dir,
                    "results-after-load-%02d.png" % click_count,
                )
                consecutive_errors = 0
            except Exception as e:
                consecutive_errors += 1
                LOGGER.warning(
                    "خطأ أثناء تحميل النتائج (%s/%s): %s",
                    consecutive_errors,
                    MAX_LOAD_MORE_ERRORS,
                    e,
                )
                if consecutive_errors < MAX_LOAD_MORE_ERRORS:
                    sb.sleep(2)

        if consecutive_errors >= MAX_LOAD_MORE_ERRORS:
            LOGGER.error("توقف التحميل بعد بلوغ حد الأخطاء المتتالية.")
        LOGGER.info("اكتمل التحميل. عدد النقرات الناجحة: %s", click_count)

        LOGGER.info("تحليل الإعلانات...")
        extracted_data = parser(sb)
        LOGGER.info("إجمالي السجلات المستخرجة بعد إزالة التكرار: %s", len(extracted_data))
        if not save_to_jsonl(extracted_data):
            LOGGER.error("تعذر حفظ النتائج.")
            raise SystemExit(1)
        if not save_to_xlsx(extracted_data):
            LOGGER.error("تعذر حفظ ملف Excel.")
            raise SystemExit(1)
        input("enter to close")
