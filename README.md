# FOSS Translations

Catalogues of Desk texts for Frappe 16 and ERPNext 16: `foss_translations/translations/uk.csv` (Ukrainian),
`de.csv` (German) and `ru.csv` (Russian).
No doctype, no hook, no patch.

Frappe merges the catalogues of the apps installed on a site in install order, so this app, installed last,
fills the texts that the standard catalogues (`frappe/locale/uk.po`, `erpnext/locale/uk.po`) leave in English.
On a site without ERPNext the ERPNext texts are simply unused.

## The rule

A row never replaces a standard translation. The test (`tests/test_catalogue.py`) fails when a key of a catalogue
is translated by the `version-16` catalogue of Frappe or ERPNext for the same language, except the keys of its
`EXCEPTIONS` (dashboard labels that Frappe 16 cuts). When upstream translates one of our texts, CI turns red and the row is dropped.

Rows for mails and print formats cover only texts of Frappe and ERPNext: this app is merged last, so a row for a text of
another app (CRM, POS Next, Nova Poshta) would replace that app's own translation. A text that ERPNext dropped because Frappe has it
now (`Company`) keeps the last ERPNext term.

Run it locally:

```sh
mkdir -p /tmp/upstream
for app in frappe erpnext; do for lang in uk de ru; do
  curl -fsSL -o /tmp/upstream/$app.$lang.po https://raw.githubusercontent.com/frappe/$app/version-16/$app/locale/$lang.po
done; done
pip install babel pytest
UPSTREAM_LOCALE=/tmp/upstream pytest
```

## License

MIT
