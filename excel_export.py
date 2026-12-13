"""Create a client-friendly Excel workbook from RightBiz listing records."""

import re
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo


HEADERS = [
    "Category", "Title", "Type", "Price", "Price (GBP)", "Investment",
    "Location", "City", "Postcode", "Postcode average (GBP)",
    "Vs postcode average (GBP)", "Description", "URL",
]
POSTCODE_RE = re.compile(
    r"\b([A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2})\b", re.IGNORECASE
)
PRICE_RE = re.compile(r"^\s*£\s*(\d[\d,]*(?:\.\d{1,2})?)\s*$")


def _price_number(value):
    """Extract a GBP amount only when the displayed text has one number."""
    match = PRICE_RE.fullmatch(str(value or ""))
    if not match:
        return None
    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return None


def _location_parts(value):
    location = str(value or "").strip()
    postcode_match = POSTCODE_RE.search(location)
    postcode = re.sub(r"\s+", " ", postcode_match.group(1)).upper() if postcode_match else ""
    city_part = location.split(",", 1)[0].strip()
    if postcode and city_part.upper() == postcode:
        city_part = ""
    city = city_part or (postcode.split()[0] if postcode else "Unspecified")
    return city, postcode


def _safe_sheet_name(value, used):
    name = re.sub(r"[\\/*?:\[\]]", " ", str(value)).strip()[:31] or "Other"
    candidate, suffix = name, 2
    while candidate.casefold() in used:
        ending = f" {suffix}"
        candidate = name[: 31 - len(ending)] + ending
        suffix += 1
    used.add(candidate.casefold())
    return candidate


def _write_sheet(workbook, title, records, used_names):
    sheet = workbook.create_sheet(_safe_sheet_name(title, used_names))
    sheet.append(HEADERS)
    for index, record in enumerate(records, start=2):
        city, postcode = _location_parts(record.get("Location"))
        sheet.append([
            record.get("Category", ""), record.get("Title", ""),
            record.get("Type", ""), record.get("Price", ""),
            _price_number(record.get("Price")), record.get("Investment", ""),
            record.get("Location", ""), city, postcode,
            f'=IF(OR(I{index}="",E{index}=""),"",IFERROR(AVERAGEIF($I$2:$I${len(records)+1},I{index},$E$2:$E${len(records)+1}),""))',
            f'=IF(OR(J{index}="",E{index}=""),"",E{index}-J{index})',
            record.get("Description", ""), record.get("URL", ""),
        ])
        if record.get("URL"):
            cell = sheet.cell(index, 13)
            cell.hyperlink = str(record["URL"])
            cell.style = "Hyperlink"
        for col in (5, 10, 11):
            sheet.cell(index, col).number_format = '"£"#,##0.00;[Red]-"£"#,##0.00'

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.row_dimensions[1].height = 30
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    widths = [16, 32, 18, 20, 16, 22, 28, 20, 14, 24, 24, 55, 48]
    for column, width in enumerate(widths, start=1):
        sheet.column_dimensions[sheet.cell(1, column).column_letter].width = width
    if records:
        table = Table(displayName=f"Listings{len(workbook.worksheets)}", ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2", showFirstColumn=False,
            showLastColumn=False, showRowStripes=True, showColumnStripes=False,
        )
        sheet.add_table(table)
    return sheet


def save_to_xlsx(data, filename="rightbiz_results.xlsx"):
    """Write all listings and useful category/city views to an XLSX workbook."""
    target = Path(filename)
    temporary = target.with_name(f".{target.name}.tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        workbook = Workbook()
        workbook.remove(workbook.active)
        used_names = set()
        _write_sheet(workbook, "All Listings", data, used_names)

        categories = defaultdict(list)
        cities = defaultdict(list)
        for record in data:
            categories[str(record.get("Category") or "Unspecified")].append(record)
            city, _ = _location_parts(record.get("Location"))
            cities[city].append(record)
        for category, records in sorted(categories.items()):
            _write_sheet(workbook, category, records, used_names)
        for city, records in sorted(cities.items()):
            _write_sheet(workbook, city, records, used_names)

        workbook.save(temporary)
        temporary.replace(target)
        return True
    except (OSError, ValueError, TypeError) as error:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        from config import LOGGER
        LOGGER.error("تعذر حفظ ملف Excel: %s", error)
        return False
