# KKR DakLak Forms

QGIS plugin for exporting Dak Lak forest-inventory data from MapInfo TAB layers into predefined Excel forms.

## Features

- Preserves the supplied Excel workbook layout while populating forms B2, B3, B4, B7, B8, B9 and B10.
- Looks up forest-status codes from the bundled Dak Lak reference workbook.
- Calculates lot-level wood, bamboo and carbon stock directly in the TAB layer:
  - `mgolo = mgo × dtich`
  - `mtnlo = mtn × dtich`
  - `mcolo = mco × dtich`

The installable QGIS plugin source is in [kkr_forms_qgis](kkr_forms_qgis/). It requires QGIS 3.22 or later and includes its Excel dependency for a self-contained installation.

## License

GPL-3.0-or-later. See [kkr_forms_qgis/LICENSE](kkr_forms_qgis/LICENSE).
