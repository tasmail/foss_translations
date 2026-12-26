# FOSS Translations

One catalogue of Ukrainian Desk texts for Frappe 16 and ERPNext 16: `foss_translations/translations/uk.csv`.
No doctype, no hook, no patch.

Frappe merges the catalogues of the apps installed on a site in install order, so this app, installed last,
fills the texts that the standard catalogues (`frappe/locale/uk.po`, `erpnext/locale/uk.po`) leave in English.
On a site without ERPNext the ERPNext texts are simply unused.

## The rule

A row never replaces a standard translation. The test (`tests/test_catalogue.py`) fails when a key of `uk.csv`
is translated by the `version-16` catalogue of Frappe or ERPNext, except the keys of its `EXCEPTIONS` (dashboard
labels that Frappe 16 cuts). When upstream translates one of our texts, CI turns red and the row is dropped.

Run it locally:

```sh
mkdir -p /tmp/upstream
curl -fsSL -o /tmp/upstream/frappe.uk.po https://raw.githubusercontent.com/frappe/frappe/version-16/frappe/locale/uk.po
curl -fsSL -o /tmp/upstream/erpnext.uk.po https://raw.githubusercontent.com/frappe/erpnext/version-16/erpnext/locale/uk.po
pip install babel pytest
UPSTREAM_LOCALE=/tmp/upstream pytest
```

## License

MIT
