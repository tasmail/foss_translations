"""The rows of `uk.csv`, `de.csv` and `ru.csv` only fill the gaps of the Frappe and ERPNext catalogues of version 16.

Frappe merges the catalogues of the installed apps in install order (`frappe.translate.get_translations_from_apps`):
a row for a text that `frappe/locale/<lang>.po` or `erpnext/locale/<lang>.po` already translates would replace the
standard word on every screen. `UPSTREAM_LOCALE` is a folder with `frappe.<lang>.po` and `erpnext.<lang>.po` (CI
downloads them).
"""

import csv
import os
from pathlib import Path

import pytest
from babel.messages.pofile import read_po

TRANSLATIONS = Path(__file__).resolve().parent.parent / "foss_translations" / "translations"
# Standard texts that Frappe 16 cuts on a number card or the sidebar of Home and Selling (approved by the owner).
EXCEPTIONS = {
	"uk": {"Total Active Items", "Total Stock Value", "Sales Orders to Deliver", "Sales Orders to Bill"},
	"de": set(),
	"ru": set(),
}


def standard_keys(lang: str) -> set[str]:
	keys = set()
	for app in ("frappe", "erpnext"):
		with open(Path(os.environ["UPSTREAM_LOCALE"]) / f"{app}.{lang}.po", "rb") as file:
			keys |= {
				message.id + (f":{message.context}" if message.context else "")
				for message in read_po(file)
				if isinstance(message.id, str) and message.id and message.string and not message.fuzzy
			}
	return keys


@pytest.mark.parametrize("lang", EXCEPTIONS)
def test_the_rows_only_fill_the_gaps_of_the_standard_catalogues(lang):
	with open(TRANSLATIONS / f"{lang}.csv", encoding="utf-8", newline="") as file:
		rows = list(csv.reader(file))
	keys = [row[0] for row in rows]
	assert rows and all(len(row) == 2 and row[1].strip() and row[1] != row[0] for row in rows)
	assert len(keys) == len(set(keys))
	standard = standard_keys(lang)
	assert len(standard) > 5000
	assert sorted(set(keys) & standard - EXCEPTIONS[lang]) == []
	# An exception that upstream no longer has is an ordinary row.
	assert EXCEPTIONS[lang] <= set(keys) & standard
