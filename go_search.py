from browser import BrowserManager
from config import LOCATION_KEYWORD, LOGGER, SELECTOR_KEYWORD, URL
from parser import parser, save_to_jsonl

if __name__ == "__main__":
    with BrowserManager(headless=False, guest=False) as sb:
        LOGGER.info("Initializing browser session...")
        sb.open(URL)
        
        # حل الكابتشا إن وجدت
        sb.solve_captcha()
        sb.sleep(3)

        # -------------------------------------------------------------
        # 1. التفاعل السريع والآمن مع بانر الكوكيز
        # -------------------------------------------------------------
        LOGGER.info("التحقق من وجود بانر الكوكيز والتفاعل معه...")
        try:
            # إزالة timeout لعدم دعم الدالة له
            if sb.is_element_visible("button#onetrust-accept-btn-handler"):
                sb.safe_click("button#onetrust-accept-btn-handler")
                LOGGER.info("تم النقر على بانر الكوكيز بنجاح.")
            else:
                LOGGER.info("بانر الكوكيز غير مرئي، جاري المتابعة...")
        except Exception as e:
            LOGGER.info(f"تم تجاوز بانر الكوكيز أو حدث خطأ: {e}")
        
        sb.sleep(1)

        # -------------------------------------------------------------
        # 2. التعامل مع نافذة التفضيلات المنبثقة (داخل الـ iframe)
        # -------------------------------------------------------------
        LOGGER.info("2. البحث عن نافذة التفضيلات (داخل الـ iframe)...")
        try:
            sb.switch_to_frame("iframe")
            if sb.is_element_visible(".iub-cmp-enable-btn"):
                sb.safe_click(".iub-cmp-enable-btn")
                LOGGER.info("تم النقر على Accept all داخل نافذة التفضيلات بنجاح.")
                sb.sleep(1.5)
            sb.switch_to_default_content()
        except Exception as e:
            LOGGER.info(f"نافذة التفضيلات لم تظهر أو تم تخطيها: {e}")
            sb.switch_to_default_content()

        # -------------------------------------------------------------
        # 3. تنفيذ البحث (القطاع والموقع)
        # -------------------------------------------------------------
        LOGGER.info("الشاشة نظيفة، البدء بخطوات البحث...")
        sb.sleep(1)

        # إدخال القطاع وتثبيته بـ Enter
        LOGGER.info("إدخال القطاع...")
        sb.wait_for_element_visible("#sector-input", timeout=20)
        sb.click("#sector-input")
        sb.type("#sector-input", SELECTOR_KEYWORD.lower())
        sb.send_keys("#sector-input", "\n")
        sb.sleep(1)

        # إدخال الموقع المستهدف
        LOGGER.info("إدخال الموقع...")
        sb.wait_for_element_visible("#location-input", timeout=20)
        sb.click("#location-input")
        sb.type("#location-input", LOCATION_KEYWORD.lower())
        sb.sleep(1)

        # النقر على زر البحث
        LOGGER.info("النقر على زر البحث...")
        sb.wait_for_element_visible("#ga4_homepage_search_businesses_button", timeout=20)
        sb.click("#ga4_homepage_search_businesses_button")
            
        LOGGER.info("تم الانتقال لصفحة النتائج بنجاح.")

        # -------------------------------------------------------------
        # 4. حلقة السكرول والضغط المستمر على "See More" حتى النهاية
        # -------------------------------------------------------------
        LOGGER.info("البدء في عملية السكرول والتحميل الإضافي لجميع الصفحات...")
        sb.sleep(3)

        click_count = 0
        max_attempts = 30
        combined_selector = (
            "li.content__body__item, .franchise-item, a.commercial-item"
        )

        while click_count < max_attempts:
            current_count = len(sb.find_elements(combined_selector))
            LOGGER.info(f"العدد الحالي المكتشف للإعلانات: {current_count}")

            sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            sb.sleep(2)

            try:
                # التحقق المباشر بدون timeout
                if sb.is_element_visible("#load-more"):
                    sb.scroll_to("#load-more")
                    element = sb.find_element("#load-more")
                    
                    if element and element.is_displayed():
                        LOGGER.info(f"النقر على زر See More (محاولة رقم {click_count + 1})...")
                        sb.js_click("#load-more")
                        click_count += 1
                        sb.sleep(4)
                        
                        new_count = len(sb.find_elements(combined_selector))
                        if new_count == current_count:
                            LOGGER.info("توقف زيادة العناصر، تم الوصول للنهاية الفعلية للنتائج.")
                            break
                    else:
                        LOGGER.info("زر See More غير ظاهر أو غير متاح.")
                        break
                else:
                    LOGGER.info("اختفى زر #load-more نهائياً، تم جلب كافة الصفحات والنتائج.")
                    break
            except Exception as e:
                LOGGER.info(f"حدث استثناء مؤقت أثناء حلقة التحميل، جاري إعادة المحاولة: {e}")
                sb.sleep(2)
                continue

        LOGGER.info(f"اكتملت عملية التحميل بنجاح. إجمالي الضغطات: {click_count}")

        # -------------------------------------------------------------
        # 5. استدعاء دالة تحليل واستخراج البيانات وتخزينها
        # -------------------------------------------------------------
        LOGGER.info("استدعاء دالة الـ Parser لاستخراج البيانات...")
        extracted_data = parser(sb)
        LOGGER.info(f"إجمالي البيانات المستخرجة والمرجعة: {len(extracted_data)}")
        if not save_to_jsonl(extracted_data):
            LOGGER.error("Could not save the extracted results.")

        input("انتهى التنفيذ بالكامل. اضغط Enter للإغلاق...")
