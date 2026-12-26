"""The rows of `uk.csv` only fill the gaps of the Frappe and ERPNext catalogues of version 16.

Frappe merges the catalogues of the installed apps in install order (`frappe.translate.get_translations_from_apps`):
a row for a text that `frappe/locale/uk.po` or `erpnext/locale/uk.po` already translates would replace the standard
word on every screen. `UPSTREAM_LOCALE` is a folder with `frappe.uk.po` and `erpnext.uk.po` (CI downloads them).
"""

import csv
import os
from pathlib import Path

from babel.messages.pofile import read_po

CATALOGUE = Path(__file__).resolve().parent.parent / "foss_translations" / "translations" / "uk.csv"
# Standard texts that Frappe 16 cuts on a number card or the sidebar of Home and Selling (approved by the owner).
EXCEPTIONS = {"Total Active Items", "Total Stock Value", "Sales Orders to Deliver", "Sales Orders to Bill"}


def standard_keys() -> set[str]:
	keys = set()
	for app in ("frappe", "erpnext"):
		with open(Path(os.environ["UPSTREAM_LOCALE"]) / f"{app}.uk.po", "rb") as file:
			keys |= {
				message.id + (f":{message.context}" if message.context else "")
				for message in read_po(file)
				if isinstance(message.id, str) and message.id and message.string and not message.fuzzy
			}
	return keys


def test_the_rows_only_fill_the_gaps_of_the_standard_catalogues():
	with open(CATALOGUE, encoding="utf-8", newline="") as file:
		rows = list(csv.reader(file))
	keys = [row[0] for row in rows]
	assert rows and all(len(row) == 2 and row[1].strip() and row[1] != row[0] for row in rows)
	assert len(keys) == len(set(keys))
	standard = standard_keys()
	assert len(standard) > 5000
	assert sorted(set(keys) & standard - EXCEPTIONS) == []
	assert EXCEPTIONS <= set(keys) & standard  # an exception that upstream no longer has is an ordinary row
