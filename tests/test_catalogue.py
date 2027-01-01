"""The rows of `uk.csv`, `de.csv` and `ru.csv` only fill the gaps of the Frappe and ERPNext catalogues of version
16, and those of `uk.csv` also the gaps of Frappe HR.

Frappe merges the catalogues of the installed apps in install order (`frappe.translate.get_translations_from_apps`):
a row for a text that `frappe/locale/<lang>.po` or `erpnext/locale/<lang>.po` already translates would replace the
standard word on every screen. `UPSTREAM_LOCALE` is a folder with `frappe.<lang>.po`, `erpnext.<lang>.po`, `hrms.pot`,
`uom_data.json` (the standard units of ERPNext) and, once Frappe HR has a Ukrainian catalogue, `hrms.uk.po` (CI
downloads them).
"""

import csv
import json
import os
import re
from pathlib import Path

import pytest
from babel.messages.pofile import read_po

TRANSLATIONS = Path(__file__).resolve().parent.parent / "foss_translations" / "translations"
# Standard texts that Frappe 16 cuts on a number card or the sidebar of Home and Selling (approved by the owner), and
# wrong standard ones: `Account` is the login of a mailbox for Frappe and the ledger account everywhere in ERPNext (the
# section of Email Account keeps the word of Frappe); in Russian `No.` is "no", `Nos` "quantity", `To Bill` "packed".
ACCOUNT = {"Account", "Account:Email Account"}
EXCEPTIONS = {
	"uk": {
		"Total Active Items",
		"Total Stock Value",
		"Sales Orders to Deliver",
		"Sales Orders to Bill",
		*ACCOUNT,
	},
	"de": set(),
	"ru": {"No.", "No.:Title of the 'row number' column", "Nos", "To Bill", *ACCOUNT}
	| {
		f"To Bill:{doctype}"
		for doctype in ("Delivery Note", "Purchase Order", "Purchase Receipt", "Sales Order")
	},
}
# Units of ERPNext that the standard catalogues translate by another meaning of the word (`Set` is "install", the German
# `Minute` the minutes of a meeting) or by another unit. Their rows have the context `UOM`, the other meaning stays.
UNITS = {
	"uk": {
		"Bar": "Бар",
		"Link": "Лінк",
		"Set": "Комплект",
	},
	"de": {
		"Bar": "Bar",
		"Kilopound-Force": "Kilopound-Force",
		"Link": "Link",
		"Microgram/Litre": "Mikrogramm/Liter",
		"Minute": "Minute",
		"Quintal": "Doppelzentner",
		"Set": "Satz",
		"Unit": "Einheit",
	},
	"ru": {
		"Are": "Ар",
		"Area": "Площадь",
		"Bar": "Бар",
		"Cable Length": "Кабельтов",
		"Cable Length (UK)": "Кабельтов (Великобритания)",
		"Cable Length (US)": "Кабельтов (США)",
		"Calorie (Food)": "Калория (пищевая)",
		"Cental": "Центал",
		"Chain": "Чейн",
		"Dram": "Драхма",
		"Grain": "Гран",
		"Hand": "Хенд",
		"Link": "Линк",
		"Pond": "Понд",
		"Rod": "Род",
		"Set": "Комплект",
		"Stone": "Стоун",
	},
}
# Units that share their text with the screens and are right there as well.
SHARED_UNITS = {
	"uk": {
		"Area": "Площа",
		"Day": "День",
		"Minute": "Хвилина",
		"Nos": "шт.",
		"Percent": "Відсоток",
		"Slug": "Слаг",
		"Week": "Тиждень",
	},
	"de": {
		"Area": "Fläche",
		"Day": "Tag",
		"Nos": "Stk",
		"Percent": "Prozent",
		"Slug": "Slug",
		"Week": "Woche",
	},
	"ru": {
		"Day": "День",
		"Minute": "Минута",
		"Nos": "шт.",
		"Percent": "Процент",
		"Slug": "Слаг",
		"Week": "Неделя",
	},
}
UNIT_DATA = "erpnext/setup/setup_wizard/data/uom_data.json"
# The sources of Frappe HR behind the screens of a payroll accountant: payroll, its reports, leave, the workspaces.
PAYROLL_SCREENS = re.compile(
	r"hrms/("
	r"payroll/doctype/(additional_salary|bulk_salary_structure_assignment|employee_cost_center|payroll_employee_detail"
	r"|payroll_entry|payroll_period(_date)?|payroll_settings|salary_component(_account)?|salary_detail"
	r"|salary_slip(_leave|_timesheet)?|salary_structure(_assignment)?|salary_withholding(_cycle)?)/"
	r"|payroll/report/(bank_remittance|employee_ctc_break_up|income_tax_deductions|salary_payments_based_on_payment_mode"
	r"|salary_register)/"
	r"|payroll/workspace/payroll/|public/js/(salary_slip_deductions|utils/payroll)"
	r"|hr/doctype/(holiday_list_assignment|leave_allocation|leave_application|leave_ledger_entry|leave_type)/"
	r"|hr/report/employee_leave_balance|hr/workspace/(hr_setup|leaves)/|hr/utils\.py|utils/holiday_list"
	r"|workspace_sidebar/(hr_setup|leaves|payroll)\.|desktop_icon/)"
)
# Numbers, a brand, codes of Indian banks and taxes, the long help on formulas, and two words that another app translates
# in its own sense (`Base` has a row for its DocType).
NOT_TRANSLATED = re.compile(r"[\d.]+$|Frappe HR$|IFSC|MICR$|PAN Number$|<h3>Help|Base$")


def standard_keys(lang: str) -> set[str]:
	keys = set()
	folder = Path(os.environ["UPSTREAM_LOCALE"])
	for path in [folder / f"{app}.{lang}.po" for app in ("frappe", "erpnext")] + list(
		folder.glob(f"hrms.{lang}.po")
	):
		with open(path, "rb") as file:
			keys |= {
				message.id + (f":{message.context}" if message.context else "")
				for message in read_po(file)
				if isinstance(message.id, str) and message.id and message.string and not message.fuzzy
			}
	return keys


def read_rows(lang: str) -> list[list[str]]:
	with open(TRANSLATIONS / f"{lang}.csv", encoding="utf-8", newline="") as file:
		return list(csv.reader(file))


def key(row: list[str]) -> str:
	"""As Frappe keys a row: a third column is the context, for a label the name of its DocType."""
	return ":".join([row[0], *row[2:]])


@pytest.mark.parametrize("lang", EXCEPTIONS)
def test_the_rows_only_fill_the_gaps_of_the_standard_catalogues(lang):
	rows = read_rows(lang)
	keys = [key(row) for row in rows]
	assert rows and all(
		# a row with a context may keep the source: it stops the fallback to the plain word
		len(row) in (2, 3) and all(row) and row[1].strip() and (row[1] != row[0] or row[2:])
		for row in rows
	)
	assert len(keys) == len(set(keys))
	standard = standard_keys(lang)
	assert len(standard) > 5000
	# Frappe looks for `source:context` before the plain source, so a row with a context replaces the plain one too.
	overridden = {key(row) for row in rows if key(row) in standard or row[0] in standard}
	# Both ways: an exception that upstream no longer has is an ordinary row.
	assert sorted(overridden) == sorted(EXCEPTIONS[lang] | {f"{unit}:UOM" for unit in UNITS[lang]})


@pytest.mark.parametrize("lang", EXCEPTIONS)
def test_the_placeholders_are_kept(lang):
	for source, target, *_context in read_rows(lang):
		assert sorted(re.findall(r"{[\w.]*}", source)) == sorted(re.findall(r"{[\w.]*}", target)), source


@pytest.mark.parametrize("lang", UNITS)
def test_a_unit_is_never_printed_as_a_word_of_the_screens(lang):
	with open(Path(os.environ["UPSTREAM_LOCALE"]) / "uom_data.json", encoding="utf-8") as file:
		units = {unit["uom_name"] for unit in json.load(file)}
	assert len(units) > 200
	words, shared = {}, set()
	for app in ("frappe", "erpnext"):
		with open(Path(os.environ["UPSTREAM_LOCALE"]) / f"{app}.{lang}.po", "rb") as file:
			for message in read_po(file):
				if not isinstance(message.id, str) or not message.id or message.context:
					continue
				if {path for path, _line in message.locations} - {UNIT_DATA}:
					shared.add(message.id)
				if message.string and not message.fuzzy:
					words[message.id] = message.string
	rows = {key(row): row[1] for row in read_rows(lang)}
	words |= rows
	doubtful = (units & shared) | {unit for unit in units if f"{unit}:UOM" in rows}
	# As Frappe prints a unit: the row with the context, then the plain word.
	printed = {unit: words.get(f"{unit}:UOM") or words.get(unit, unit) for unit in doubtful}
	assert printed == UNITS[lang] | SHARED_UNITS[lang]


def test_the_payroll_screens_are_in_ukrainian():
	translated = standard_keys("uk") | {key(row) for row in read_rows("uk")}
	with open(Path(os.environ["UPSTREAM_LOCALE"]) / "hrms.pot", "rb") as file:
		texts = {
			message.id
			for message in read_po(file)
			if message.id and any(PAYROLL_SCREENS.match(path) for path, _line in message.locations)
		}
	assert len(texts) > 600
	assert sorted(text for text in texts - translated if not NOT_TRANSLATED.match(text)) == []
