# Rightbiz Scraper

A Python scraper for collecting visible business listings from Rightbiz search results and saving them as JSONL.

## Requirements

- Windows
- Python 3.13 (or another version compatible with SeleniumBase)
- Internet access and a browser supported by SeleniumBase

## Install and run

Open PowerShell in the project directory and run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python go_search.py
```

The browser opens in visible mode. When extraction finishes, results are saved to `rightbiz_results.jsonl` in the project directory, with one JSON record per line.

## Change the search

Edit `SELECTOR_KEYWORD` and `LOCATION_KEYWORD` in `config.py` to choose a different business type and location.

## Project files

- `go_search.py`: starts the browser, searches, and loads results.
- `browser.py`: manages the browser session.
- `parser.py`: parses listing cards and writes JSONL output.
- `config.py`: search settings and logging.

## Publish to GitHub

Create an empty repository on GitHub, then run these commands from the project directory:

```powershell
git init
git add .
git commit -m "Prepare Rightbiz scraper"
git branch -M main
git remote add origin https://github.com/USERNAME/REPOSITORY.git
git push -u origin main
```

Replace `USERNAME/REPOSITORY` with the repository path. `.gitignore` excludes the virtual environment, local results, and downloaded files.

## Responsible use

Use the scraper in accordance with the website's terms and applicable laws. Keep requests moderate, and do not collect or publish personal data or content you do not have the right to use.

---

# أداة استخراج بيانات Rightbiz

سكربت Python لجمع بيانات الإعلانات الظاهرة في نتائج البحث على موقع Rightbiz وحفظها بصيغة JSONL.

## المتطلبات

- Windows
- Python 3.13 أو إصدار آخر متوافق مع SeleniumBase
- اتصال بالإنترنت ومتصفح يدعمه SeleniumBase

## التثبيت والتشغيل

افتح PowerShell داخل مجلد المشروع ونفّذ:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python go_search.py
```

يفتح المتصفح بوضع العرض. بعد اكتمال الاستخراج، تُحفظ النتائج في `rightbiz_results.jsonl` داخل مجلد المشروع، ويحتوي كل سطر على سجل JSON واحد.

## تغيير البحث

عدّل `SELECTOR_KEYWORD` و`LOCATION_KEYWORD` في `config.py` لاختيار نوع نشاط وموقع مختلفين.

## ملفات المشروع

- `go_search.py`: تشغيل المتصفح والبحث وتحميل النتائج.
- `browser.py`: إدارة جلسة المتصفح.
- `parser.py`: تحليل بطاقات الإعلانات وكتابة ملف JSONL.
- `config.py`: إعدادات البحث وتسجيل الأحداث.

## النشر على GitHub

أنشئ مستودعًا فارغًا على GitHub، ثم نفّذ الأوامر التالية من مجلد المشروع:

```powershell
git init
git add .
git commit -m "Prepare Rightbiz scraper"
git branch -M main
git remote add origin https://github.com/USERNAME/REPOSITORY.git
git push -u origin main
```

استبدل `USERNAME/REPOSITORY` بمسار المستودع. يستثني `.gitignore` البيئة الافتراضية وملفات النتائج والتنزيلات المحلية.

## الاستخدام المسؤول

استخدم السكربت بما يتوافق مع شروط الموقع والقوانين المعمول بها. اجعل الطلبات معتدلة، ولا تجمع أو تنشر بيانات شخصية أو محتوى لا تملك حق استخدامه.
