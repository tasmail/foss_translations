"""The rows of `uk.csv`, `de.csv` and `ru.csv` only fill the gaps of the Frappe and ERPNext catalogues of version
16, and those of `uk.csv` also the gaps of Frappe HR.

Frappe merges the catalogues of the installed apps in install order (`frappe.translate.get_translations_from_apps`):
a row for a text that `frappe/locale/<lang>.po` or `erpnext/locale/<lang>.po` already translates would replace the
standard word on every screen. `UPSTREAM_LOCALE` is a folder with `frappe.<lang>.po`, `erpnext.<lang>.po`, `hrms.pot`
and, once Frappe HR has a Ukrainian catalogue, `hrms.uk.po` (CI downloads them).
"""

import csv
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
		len(row) in (2, 3) and all(row) and row[1].strip() and row[1] != row[0] for row in rows
	)
	assert len(keys) == len(set(keys))
	standard = standard_keys(lang)
	assert len(standard) > 5000
	# Frappe looks for `source:context` before the plain source, so a row with a context replaces the plain one too.
	overridden = {key(row) for row in rows if key(row) in standard or row[0] in standard}
	# Both ways: an exception that upstream no longer has is an ordinary row.
	assert sorted(overridden) == sorted(EXCEPTIONS[lang])


@pytest.mark.parametrize("lang", EXCEPTIONS)
def test_the_placeholders_are_kept(lang):
	for source, target, *_context in read_rows(lang):
		assert sorted(re.findall(r"{[\w.]*}", source)) == sorted(re.findall(r"{[\w.]*}", target)), source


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
