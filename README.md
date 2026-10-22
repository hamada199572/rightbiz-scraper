# RightBiz Scraper

**English** | [العربية](#rightbiz-scraper-بالعربية)

A small Python script that searches RightBiz, loads more listings, extracts listing details, removes duplicates, and saves the results as JSON Lines (JSONL).

## Requirements

- Python 3
- Google Chrome
- Internet connection

## Setup

Run these commands in PowerShell from the project folder:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configure and run

Edit `SELECTOR_KEYWORD` and `LOCATION_KEYWORD` in `config.py`. The same file contains the limit for loading more results.

```powershell
python go_search.py
```

The script opens a browser window and saves results to `rightbiz_results.jsonl` in the project folder. Each line contains one listing. A new run replaces the previous results file. Press Enter when prompted to close the script.

If a CAPTCHA appears, the script calls SeleniumBase's `solve_captcha()` method.

## Project files

- `go_search.py` — runs the search and loads results.
- `browser.py` — opens and closes the SeleniumBase browser session.
- `parser.py` — extracts listing fields, removes duplicates, and writes JSONL.
- `config.py` — search terms and loading limits.
- `requirements.txt` — Python dependencies.

---

## RightBiz Scraper بالعربية

سكربت Python بسيط يبحث في موقع RightBiz، ويحمّل المزيد من الإعلانات، ويستخرج بياناتها، ويحذف المكرر، ثم يحفظ النتائج بصيغة JSONL.

### المتطلبات

- Python 3
- متصفح Google Chrome
- اتصال بالإنترنت

### الإعداد

نفّذ الأوامر التالية في PowerShell من مجلد المشروع:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### ضبط البحث والتشغيل

عدّل `SELECTOR_KEYWORD` و`LOCATION_KEYWORD` في ملف `config.py`. يحتوي الملف نفسه أيضًا على الحد الأقصى لتحميل المزيد من النتائج.

```powershell
python go_search.py
```

يفتح السكربت نافذة متصفح ويحفظ النتائج في `rightbiz_results.jsonl` داخل مجلد المشروع، ويحتوي كل سطر على إعلان واحد. يستبدل كل تشغيل ملف النتائج السابق. اضغط Enter عند ظهور الطلب لإغلاق السكربت.

إذا ظهرت CAPTCHA، يستدعي السكربت الدالة `solve_captcha()` من SeleniumBase.

### ملفات المشروع

- `go_search.py` — ينفّذ البحث ويحمّل النتائج.
- `browser.py` — يفتح جلسة متصفح SeleniumBase ويغلقها.
- `parser.py` — يستخرج بيانات الإعلانات ويحذف المكرر ويحفظ النتائج بصيغة JSONL.
- `config.py` — كلمات البحث وحدود التحميل.
- `requirements.txt` — مكتبات Python المطلوبة.
