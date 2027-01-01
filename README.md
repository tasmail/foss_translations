# FOSS Translations

Catalogues of Desk texts for Frappe 16 and ERPNext 16: `foss_translations/translations/uk.csv` (Ukrainian),
`de.csv` (German) and `ru.csv` (Russian). The Ukrainian one also has the payroll and leave screens of Frappe HR 16.
No doctype, no hook, no patch.

Frappe merges the catalogues of the apps installed on a site in install order, so this app, installed last,
fills the texts that the standard catalogues (`frappe/locale/uk.po`, `erpnext/locale/uk.po`) leave in English.
On a site without ERPNext the ERPNext texts are simply unused.

## The rule

A row never replaces a standard translation. The test (`tests/test_catalogue.py`) fails when a key of a catalogue
is translated by the `version-16` catalogue of Frappe or ERPNext for the same language, except the keys of its
`EXCEPTIONS` (dashboard labels that Frappe 16 cuts, and standard words that are wrong in ERPNext). When upstream translates one of our texts, CI turns red and the row is dropped.

Rows for mails and print formats cover only texts of Frappe and ERPNext: this app is merged last, so a row for a text of
another app (CRM, POS Next, Nova Poshta) would replace that app's own translation. A text that ERPNext dropped because Frappe has it
now (`Company`) keeps the last ERPNext term.

Run it locally:

```sh
mkdir -p /tmp/upstream
for app in frappe erpnext; do for lang in uk de ru; do
  curl -fsSL -o /tmp/upstream/$app.$lang.po https://raw.githubusercontent.com/frappe/$app/version-16/$app/locale/$lang.po
done; done
curl -fsSL -o /tmp/upstream/uom_data.json https://raw.githubusercontent.com/frappe/erpnext/version-16/erpnext/setup/setup_wizard/data/uom_data.json
curl -fsSL -o /tmp/upstream/hrms.pot https://raw.githubusercontent.com/frappe/hrms/v16.62.0/hrms/locale/main.pot
pip install babel pytest
UPSTREAM_LOCALE=/tmp/upstream pytest
```

## Frappe HR

Frappe HR has no Ukrainian catalogue. `uk.csv` has the texts of the screens that a payroll accountant uses (payroll, its
reports, leave, the workspaces); the test takes them from the `main.pot` of the tag that CI names and fails on a text
without a row. Attendance, recruitment, expenses and appraisals stay in English. When Frappe HR gets a Ukrainian
catalogue, CI turns red and our rows for its texts are dropped.

A short word that another app translates in its own sense (`Base` of a VAT form, `Branch` of Nova Poshta) gets a third
column, the context: for a label it is the name of the DocType, and the row works there only.

## Units

`Set`, `Bar` or `Link` is a unit of ERPNext and also a word of the screens. A print format asks for a unit with the
context `UOM` and takes the plain word when there is no such row, so a unit whose standard word is wrong has a row with
the context `UOM`, even when it equals the source (the German `Minute`). CI turns red when another standard unit starts
to share its text with the screens.

## License

MIT
