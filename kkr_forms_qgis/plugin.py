# -*- coding: utf-8 -*-
"""QGIS plugin for Dak Lak forest inventory forms."""
import os
import sys
import re
from collections import defaultdict
from copy import copy
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QAction, QCheckBox, QComboBox, QDialog, QFileDialog,
    QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout)
from qgis.core import QgsProject, QgsVectorLayer, QgsMapLayerProxyModel
from qgis.gui import QgsMapLayerComboBox

ROOT = os.path.dirname(__file__)
VENDOR = os.path.join(ROOT, "vendor")
NUMBER_FORMAT = "#,##0.00"
if VENDOR not in sys.path:
    sys.path.insert(0, VENDOR)

class KKRFormsPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None

    def initGui(self):
        self.action = QAction("Xuất biểu KKR Đắk Lắk", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addPluginToMenu("Biểu mẫu KKR", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action:
            self.iface.removePluginMenu("Biểu mẫu KKR", self.action)
            self.iface.removeToolBarIcon(self.action)

    def run(self):
        if self.dialog is None:
            self.dialog = ExportDialog(self.iface)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

class ExportDialog(QDialog):
    # Sheet names are deliberately the same as the supplied workbook template.
    FORM_SHEETS = [("B2", "B2"), ("B3", "B3"), ("B4", "B4"),
                   ("B7", "B7"), ("B8", "B8"), ("B9", "B9"), ("B10", "B10")]

    def __init__(self, iface):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.setWindowTitle("Xuất biểu kiểm kê rừng KKR Đắk Lắk")
        self.resize(560, 630)
        form = QFormLayout()
        self.layer_box = QgsMapLayerComboBox()
        self.layer_box.setFilters(QgsMapLayerProxyModel.PolygonLayer)
        form.addRow("Lớp MapInfo/QGIS:", self.layer_box)
        self.status_box = QComboBox()
        form.addRow("Trường mã trạng thái:", self.status_box)
        self.owner_box = QComboBox()
        form.addRow("Chủ rừng:", self.owner_box)
        self.selected = QCheckBox("Chỉ xuất các đối tượng đang chọn")
        form.addRow("", self.selected)
        self.output = QLineEdit()
        self.output.setPlaceholderText("Chọn tên tệp Excel đầu ra")
        browse = QPushButton("Chọn tệp…")
        path_row = QHBoxLayout(); path_row.addWidget(self.output, 1); path_row.addWidget(browse)
        form.addRow("Tệp Excel:", path_row)
        self.forms = {}
        form_grid = QHBoxLayout()
        for code, _ in self.FORM_SHEETS:
            cb = QCheckBox("Biểu " + code[1:]); cb.setChecked(True); self.forms[code] = cb; form_grid.addWidget(cb)
        form.addRow("Biểu xuất:", form_grid)
        note = QLabel("Xuất theo nguyên file biểu mẫu đã cung cấp. Plugin tra 55 mã trạng thái từ bảng mã kèm theo; chỉ điền dữ liệu, không thay đổi bố cục hay định dạng mẫu.")
        note.setWordWrap(True)

        stock_group = QGroupBox("Tính trữ lượng cho lô")
        stock_layout = QVBoxLayout(stock_group)
        self.stock_selected = QCheckBox("Chỉ tính các lô đang chọn")
        self.stock_button = QPushButton("Tính và cập nhật MGỗ lô, MTN lô, MCác-bon lô")
        self.stock_button.setObjectName("PrimaryBtn")
        stock_layout.addWidget(QLabel("MGỗ lô = mgo × dtich; MTN lô = mtn × dtich; MCác-bon lô = mco × dtich"))
        stock_layout.addWidget(self.stock_selected)
        stock_layout.addWidget(self.stock_button)

        self.go = QPushButton("Xuất các biểu Excel")
        self.go.setObjectName("PrimaryBtn")
        buttons = QHBoxLayout(); buttons.addStretch(1); close = QPushButton("Đóng"); buttons.addWidget(self.go); buttons.addWidget(close)
        root = QVBoxLayout(self); root.addLayout(form); root.addWidget(note); root.addWidget(stock_group); root.addStretch(); root.addLayout(buttons)
        self.layer_box.layerChanged.connect(self.refresh_layer)
        browse.clicked.connect(self.choose_output)
        self.stock_button.clicked.connect(self.calculate_and_update_stocks)
        self.go.clicked.connect(self.export)
        close.clicked.connect(self.hide)
        self.refresh_layer(self.layer_box.currentLayer())

    def calculate_and_update_stocks(self):
        layer = self.layer_box.currentLayer()
        if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
            QMessageBox.warning(self, "Thiếu lớp", "Chọn lớp MapInfo polygon cần cập nhật.")
            return
        required = {
            "Diện tích lô (dtich)": find_field(layer, "dtich"),
            "Trữ lượng gỗ/ha (mgo)": find_field(layer, "mgo"),
            "Trữ lượng tre nứa/ha (mtn)": find_field(layer, "mtn"),
            "Trữ lượng các-bon/ha (mco)": find_field(layer, "mco"),
            "Trữ lượng gỗ lô (mgolo)": find_field(layer, "mgolo"),
            "Trữ lượng tre nứa lô (mtnlo)": find_field(layer, "mtnlo"),
            "Trữ lượng các-bon lô (mcolo)": find_field(layer, "mcolo"),
        }
        missing = [label for label, field in required.items() if not field]
        if missing:
            QMessageBox.warning(self, "Thiếu trường", "Lớp đang chọn thiếu: " + ", ".join(missing))
            return
        features = list(layer.getSelectedFeatures() if self.stock_selected.isChecked() else layer.getFeatures())
        if not features:
            QMessageBox.information(self, "Không có dữ liệu", "Không có lô phù hợp để tính.")
            return

        own_edit_session = False
        if not layer.isEditable():
            if not layer.startEditing():
                QMessageBox.critical(self, "Không thể cập nhật", "QGIS không thể mở lớp này để biên tập. Kiểm tra quyền ghi file TAB/DAT.")
                return
            own_edit_session = True

        fields = layer.fields()
        area_idx = fields.indexFromName(required["Diện tích lô (dtich)"])
        mgo_idx = fields.indexFromName(required["Trữ lượng gỗ/ha (mgo)"])
        mtn_idx = fields.indexFromName(required["Trữ lượng tre nứa/ha (mtn)"])
        mco_idx = fields.indexFromName(required["Trữ lượng các-bon/ha (mco)"])
        mgolo_idx = fields.indexFromName(required["Trữ lượng gỗ lô (mgolo)"])
        mtnlo_idx = fields.indexFromName(required["Trữ lượng tre nứa lô (mtnlo)"])
        mcolo_idx = fields.indexFromName(required["Trữ lượng các-bon lô (mcolo)"])
        wood_decimals = fields.at(mgolo_idx).precision()
        bamboo_decimals = fields.at(mtnlo_idx).precision()
        carbon_decimals = fields.at(mcolo_idx).precision()
        changed, skipped = 0, 0
        layer.beginEditCommand("Tính trữ lượng lô")
        try:
            for feature in features:
                area = number_or_none(feature[area_idx])
                if area is None:
                    skipped += 1
                    continue
                mgo = asfloat(feature[mgo_idx])
                mtn = asfloat(feature[mtn_idx])
                mco = asfloat(feature[mco_idx])
                mgolo, mtnlo, mcolo = calculate_lot_stocks(
                    area, mgo, mtn, mco, wood_decimals, bamboo_decimals, carbon_decimals)
                ok_g = layer.changeAttributeValue(feature.id(), mgolo_idx, mgolo)
                ok_t = layer.changeAttributeValue(feature.id(), mtnlo_idx, mtnlo)
                ok_c = layer.changeAttributeValue(feature.id(), mcolo_idx, mcolo)
                if not (ok_g and ok_t and ok_c):
                    raise RuntimeError("Không thể ghi giá trị cho lô có ID %s." % feature.id())
                changed += 1
        except Exception as exc:
            layer.destroyEditCommand()
            if own_edit_session:
                layer.rollBack()
            QMessageBox.critical(self, "Không thể cập nhật", str(exc))
            return
        layer.endEditCommand()

        if own_edit_session:
            if not layer.commitChanges():
                details = "\n".join(layer.commitErrors())
                layer.rollBack()
                QMessageBox.critical(self, "Không thể lưu", details or "QGIS không thể lưu thay đổi vào lớp TAB.")
                return
            save_message = "Đã lưu trực tiếp vào lớp TAB."
        else:
            save_message = "Lớp đang trong chế độ biên tập; bấm Lưu thay đổi trong QGIS để ghi vào file TAB."
        layer.triggerRepaint()
        message = "Đã cập nhật %d lô.\n%s" % (changed, save_message)
        if skipped:
            message += "\nBỏ qua %d lô không có diện tích hợp lệ." % skipped
        QMessageBox.information(self, "Đã tính trữ lượng lô", message)

    def choose_output(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu bộ biểu Excel", "Bieu_KKR_DakLak.xlsx", "Excel (*.xlsx)")
        if path:
            if not path.lower().endswith(".xlsx"): path += ".xlsx"
            self.output.setText(path)

    def refresh_layer(self, layer):
        self.status_box.clear(); self.owner_box.clear(); self.owner_box.addItem("Tất cả chủ rừng", None)
        if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
            return
        names = layer.fields().names()
        status_names = [n for n in names if n.lower() in ("maldlr", "mal dlr", "sldlr", "ldlr")]
        self.status_box.addItems(status_names or names)
        owner_field = find_field(layer, "machur", "churung")
        if owner_field:
            choices = {}
            for f in layer.getFeatures():
                v = f[owner_field]
                if v is not None and str(v).strip(): choices[str(v)] = str(f[find_field(layer, "churung")]) if find_field(layer, "churung") else str(v)
            for code, name in sorted(choices.items(), key=lambda x: x[1].lower()):
                self.owner_box.addItem(name, code)

    def export(self):
        layer = self.layer_box.currentLayer()
        out_path = self.output.text().strip()
        selected_forms = [code for code, cb in self.forms.items() if cb.isChecked()]
        if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
            QMessageBox.warning(self, "Thiếu lớp", "Chọn lớp polygon MapInfo đã nạp trong QGIS."); return
        if not out_path:
            QMessageBox.warning(self, "Thiếu tệp", "Chọn nơi lưu tệp Excel."); return
        if not selected_forms:
            QMessageBox.warning(self, "Chưa chọn biểu", "Chọn ít nhất một biểu để xuất."); return
        try:
            rows = list(layer.getSelectedFeatures() if self.selected.isChecked() else layer.getFeatures())
            owner_code = self.owner_box.currentData()
            owner_field = find_field(layer, "machur")
            if owner_code is not None and owner_field:
                rows = [f for f in rows if norm(f[owner_field]) == norm(owner_code)]
            if not rows:
                QMessageBox.information(self, "Không có dữ liệu", "Không có lô phù hợp với điều kiện đã chọn."); return
            state_field = self.status_box.currentText()
            statuses = load_statuses(os.path.join(ROOT, "resources", "codes_reference.xlsx"))
            records = [feature_record(f, layer, state_field, statuses) for f in rows]
            build_workbook(out_path, selected_forms, records, statuses, layer.name())
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất biểu", str(exc)); return
        unknown = sum(1 for r in records if r["code"] is None or r["code"] not in statuses)
        msg = "Đã xuất %d biểu từ %d lô:\n%s" % (len(selected_forms), len(rows), out_path)
        if unknown: msg += "\nCó %d lô có mã chưa tra được; mã được giữ nguyên trong biểu chi tiết." % unknown
        QMessageBox.information(self, "Đã xuất biểu", msg)


def find_field(layer, *aliases):
    by_lower = {f.name().lower(): f.name() for f in layer.fields()}
    for name in aliases:
        if name.lower() in by_lower: return by_lower[name.lower()]
    return None

def getv(feature, layer, *names, default=None):
    field = find_field(layer, *names)
    if not field: return default
    value = feature[field]
    return default if value is None else value

def norm(value):
    if value is None: return ""
    try:
        number = float(value)
        if number.is_integer(): return str(int(number))
    except Exception: pass
    return str(value).strip().upper()

def asfloat(value, default=0.0):
    try: return float(value)
    except Exception: return default

def asint(value, default=0):
    try: return int(float(value))
    except Exception: return default

def number_or_none(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(value)
    except Exception:
        return None

def calculate_lot_stocks(area, mgo, mtn, mco, wood_decimals=2, bamboo_decimals=2, carbon_decimals=2):
    """Return lot stocks rounded to each destination field's available precision."""
    wood_decimals = wood_decimals if wood_decimals is not None and wood_decimals >= 0 else 2
    bamboo_decimals = bamboo_decimals if bamboo_decimals is not None and bamboo_decimals >= 0 else 2
    carbon_decimals = carbon_decimals if carbon_decimals is not None and carbon_decimals >= 0 else 2
    return (
        round(mgo * area, wood_decimals),
        round(mtn * area, bamboo_decimals),
        round(mco * area, carbon_decimals),
    )

def dispute_flag(value):
    """Convert source coding to the 0/1 convention required by B2."""
    code = asint(value, -1)
    if code == 1:
        return 1
    # Existing KKR layers use 2 for the ordinary no-dispute state.
    return 0

def load_statuses(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["PL1_TT16"]
    result = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        code = row[2] if len(row) > 2 else None
        if code is None: continue
        try: code = int(float(code))
        except Exception: continue
        result[code] = {"label": str(row[1] or ""), "symbol": str(row[3] or ""), "stock": str(row[4] or "")}
    wb.close()
    return result

def feature_record(feature, layer, status_field, statuses):
    raw_code = feature[status_field] if status_field else None
    code = None
    try: code = int(float(raw_code))
    except Exception:
        raw = str(raw_code or "").strip().upper()
        code = next((k for k,v in statuses.items() if v["symbol"].upper() == raw), None)
    status = statuses.get(code, {})
    def g(*aliases, **kwargs): return getv(feature, layer, *aliases, **kwargs)
    rec = {"fid": feature.id(), "code": code, "status": status.get("label", str(raw_code or "")),
      "symbol": status.get("symbol", ""), "area": asfloat(g("dtich")),
      "tk": str(g("tk", default="") or ""), "khoanh": str(g("khoanh", default="") or ""),
      "lo": str(g("lo", default="") or ""), "sheet": str(g("tobando", default="") or ""),
      "plotno": str(g("thuad", "ddanh", default="") or ""), "tree": str(g("sldlr", "ldlr", default="") or ""),
      "year": asint(g("namtr")), "age": asint(g("captuoi")),
      "mgo": asfloat(g("mgolo")), "mtn": asfloat(g("mtnlo")), "mco": asfloat(g("mcolo")),
      "purpose": asint(g("mamdsd")), "owner_type": asint(g("dtuong")),
      "owner_code": norm(g("machur")), "owner": str(g("churung", default="") or ""),
      "contractor": str(g("nguoink", default="") or ""),
      "dispute": dispute_flag(g("trchap")), "rights": asint(g("quyensd")),
      "term": g("thoihansd", default=""), "use": str(g("mdsd", default="") or ""),
      "species": str(g("sldlr", "ldlr", default="") or ""), "commune": str(g("xa", default="") or ""),
      "maxa": norm(g("maxa")), "lapdia": asint(g("lapdia")), "nggocr": asint(g("nggocr")),
      "nggocrt": asint(g("nggocrt")), "kind": "natural", "site": 0, "forest_type": "wood", "volume_class": 0}
    if code is not None:
        rec["kind"] = "natural" if 1 <= code <= 40 else ("plantation" if 41 <= code <= 52 else "nonforest")
        rec["volume_class"] = 1 if code in (4,9,14,19,24) else (2 if code in (5,10,15,20,25) else (3 if code in (6,11,16,21,26) else (4 if code in (7,12,17,22,27) else (5 if code in (8,13,18,23,28) else 0))))
        rec["forest_type"] = ("natural" if code <= 28 else "mangrove" if 29 <= code <= 32 else "bamboo" if 33 <= code <= 34 else "mixed" if 35 <= code <= 36 else "palm" if 37 <= code <= 40 else "plantation" if 41 <= code <= 52 else "nonforest")
    code_site = {1:1,2:2,3:3,4:1,5:1,6:1,7:1,8:1,9:1,10:1,11:1,12:1,13:1,14:1,15:1,16:1,17:1,18:1,19:1,20:1,21:1,22:1,23:1,24:2,25:2,26:2,27:2,28:2,29:3,30:3,31:3,32:4,33:1,34:2,35:1,36:2,37:1,38:2,39:3,40:4,41:1,42:2,43:3,44:3,45:3,46:4,47:1,48:2,49:1,50:2,51:3,52:4}
    rec["site"] = rec["lapdia"] if rec["lapdia"] in (1,2,3,4) else code_site.get(code,0)
    return rec

def build_workbook(out_path, selected_forms, records, statuses, layer_name):
    from openpyxl import load_workbook
    template = os.path.join(ROOT, "resources", "forms_template.xlsx")
    wb = load_workbook(template)
    wb.properties.creator = "NDT"
    wb.properties.lastModifiedBy = "NDT"
    wanted = {sheet for code, sheet in ExportDialog.FORM_SHEETS if code in selected_forms}
    for name in list(wb.sheetnames):
        if name not in wanted: del wb[name]
    if "B2" in selected_forms: fill_form02(wb["B2"], records)
    if "B3" in selected_forms: fill_summary(wb["B3"], records, False)
    if "B4" in selected_forms: fill_summary(wb["B4"], records, True)
    if "B7" in selected_forms: fill_form07(wb["B7"], records)
    if "B8" in selected_forms: fill_age_form(wb["B8"], records, False)
    if "B9" in selected_forms: fill_age_form(wb["B9"], records, True)
    if "B10" in selected_forms: fill_form10(wb["B10"], records)
    wb.save(out_path)

def fill_form02(ws, records):
    # The supplied B2 layout has five data rows before the signature block.
    data_start, signature_row, slots = 7, 12, 5
    _extend_table(ws, data_start, signature_row, slots, len(records), 13)
    for i, r in enumerate(records):
        row = data_start+i
        vals = [i+1, r["tk"], r["khoanh"], r["lo"], round(r["area"], 2),
                r["symbol"] or r["status"], r["tree"], r["year"] or None,
                round(r["mgo"], 2), round(r["mtn"], 2), round(r["mco"], 2),
                r["contractor"], r["dispute"]]
        for c,v in enumerate(vals,1):
            ws.cell(row,c,v)
            if c in (5, 9, 10, 11):
                ws.cell(row,c).number_format = NUMBER_FORMAT
    if records:
        owners = sorted({r["owner"] for r in records if r["owner"]})
        communes = sorted({r["commune"] for r in records if r["commune"]})
        ws.cell(2,1,"Chủ rừng: " + (owners[0] if len(owners) == 1 else "Tổng hợp"))
        ws.cell(3,1,"Xã: %s     Tỉnh: Đắk Lắk" % (communes[0] if len(communes) == 1 else "Tổng hợp"))

def _status_set(code):
    if code == 0: return set(range(1,54))
    if code == 1100: return set(range(1,53))
    if code == 1110: return set(range(1,41))
    if code == 1111: return set(range(1,4))
    if code == 1112: return set(range(4,41))
    if code == 1120: return set(range(41,53))
    if code == 1121: return {r for r in range(41,53) if r % 3 == 1}
    if code == 1122: return {r for r in range(41,53) if r % 3 == 2}
    if code == 1123: return {r for r in range(41,53) if r % 3 == 0}
    if code == 1200: return set(range(1,53))
    if code == 1210: return {n for n in range(1,53) if _site_for(n)==1}
    if code == 1220: return {n for n in range(1,53) if _site_for(n)==2}
    if code == 1230: return {n for n in range(1,53) if _site_for(n)==3}
    if code == 1231: return {3,29,39,44,51}
    if code == 1232: return {30,45}
    if code == 1233: return {31,43}
    if code == 1240: return {n for n in range(1,53) if _site_for(n)==4}
    if code == 1300: return set(range(1,41))
    if code == 1310: return set(range(1,29))
    if code == 1311: return set(range(1,9))
    if code == 1312: return set(range(9,14))
    if code == 1313: return set(range(14,19))
    if code == 1314: return set(range(19,24))
    if code == 1320: return {33,34}
    if code == 1330: return {35,36}
    if code == 1340: return {37,38,39,40}
    if code == 1400: return set(range(4,29))
    if code in (1410,1420,1430,1440,1450):
        level=code//10-141
        return {n for n in range(4,29) if _volume_class(n)==level+1}
    if code == 2000: return {53,54,55}
    if code == 2010: return {53}
    if code == 2020: return {54}
    if code == 2030: return {55}
    return set()

def _site_for(code):
    if code in (1,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,33,35,37,41,43,47,49): return 1
    if code in (2,24,25,26,27,28,34,36,38,42,48,50): return 2
    if code in (3,29,30,31,39,44,45,51): return 3
    if code in (32,40,46,52): return 4
    return 0

def _record_matches_summary(record, row_code, status_set):
    if row_code in (1121,1122,1123):
        return record["code"] in range(41,53) and record["nggocrt"] == row_code-1120
    return record["code"] in status_set

def _volume_class(code):
    if code in (4,9,14,19,24): return 1
    if code in (5,10,15,20,25): return 2
    if code in (6,11,16,21,26): return 3
    if code in (7,12,17,22,27): return 4
    if code in (8,13,18,23,28): return 5
    return 0

def fill_summary(ws, records, volume):
    # Column C of the supplied template contains the reporting code.
    for row in range(1, ws.max_row+1):
        code = ws.cell(row,3).value
        if code is None: continue
        try: code=int(str(code).strip())
        except Exception: continue
        matches=_status_set(code)
        col_values=[0.0]*15
        for r in records:
            if not _record_matches_summary(r, code, matches): continue
            amount = (r["mtn"] if r["code"] in (33,34,47,48) else r["mgo"]) if volume else r["area"]
            purpose=r["purpose"]
            col_values[0]+=amount
            if 1<=purpose<=7:
                col_values[1]+=amount
                if 1<=purpose<=4: col_values[1+purpose]+=amount
                else: col_values[6]+=amount
            elif 8<=purpose<=12:
                col_values[7]+=amount; col_values[purpose]+=amount
            elif 13<=purpose<=15: col_values[13]+=amount
            elif purpose>=16: col_values[14]+=amount
        for j,val in enumerate(col_values,4):
            ws.cell(row,j,round(val,2) if val else 0)
            ws.cell(row,j).number_format = NUMBER_FORMAT

def fill_form07(ws, records):
    units=defaultdict(list)
    for r in records: units[r["commune"] or "Chưa xác định"].append(r)
    def metrics(group):
        forest=[x for x in group if x["code"] is not None and x["code"]<=52]
        natural=[x for x in forest if x["kind"]=="natural"]
        planted=[x for x in forest if x["kind"]=="plantation"]
        by_use=defaultdict(float)
        for x in forest: by_use[x["purpose"]]+=x["area"]
        special=sum(by_use[i] for i in range(1,8))
        protection=sum(by_use[i] for i in range(8,13))
        production=sum(by_use[i] for i in range(13,16))
        other=by_use[16]
        not_yet=sum(x["area"] for group_item in group if group_item["code"]==53)
        use_total=sum(by_use.values())
        return [None, sum(x["area"] for x in forest), sum(x["area"] for x in natural),
                sum(x["area"] for x in planted), not_yet, use_total, special, protection, production, other, None]
    _put_row(ws,8,[None,"Tổng"]+metrics(records), range(3, 13))
    start, signature_row, slots = 9, 15, 6
    _extend_table(ws, start, signature_row, slots, len(units), 13)
    for i,(name,group) in enumerate(sorted(units.items())):
        _put_row(ws,start+i,[i+1,name]+metrics(group), range(3, 13))

def fill_age_form(ws, records, volume):
    grouped=defaultdict(lambda:[0.0]*6)
    for r in records:
        if r["kind"]!="plantation": continue
        species=r["species"] or r["tree"] or "Chưa xác định"
        amount=(r["mtn"] if r["code"] in (47,48) else r["mgo"]) if volume else r["area"]
        grouped[species][0]+=amount
        if 1 <= r["age"] <= 5: grouped[species][r["age"]]+=amount
    items=sorted(grouped.items())
    if ws.title == "B8":
        data_start, signature_row, slots = 7, 20, 13
    else:
        data_start, signature_row, slots = 7, 16, 9
    _extend_table(ws, data_start, signature_row, slots, len(items), 8)
    for i,(species,vals) in enumerate(items):
        _put_row(ws, data_start+i, [i+1, species, round(vals[0],2)] + [round(v,2) for v in vals[1:]], range(3, 9))

def fill_form10(ws, records):
    # The workbook structure is: four tenure groups, each with no dispute/dispute and three forest classes.
    totals=defaultdict(float)
    for r in records:
        right=r["rights"]
        if right not in (1,2,3,4): continue
        contest=1 if r["dispute"] else 0
        kind=0 if r["kind"]=="natural" else 1 if r["kind"]=="plantation" else 2
        owner=r["owner_type"]
        totals[(right,contest,kind,owner)]+=r["area"]
    for section, base in ((1,7),(2,16),(3,25),(4,34)):
        for contest in (0,1):
            for kind in range(3):
                row=base+2+contest*4+kind
                vals=[0.0]*10
                owner_cols={4:(1,),5:(2,),6:(3,),7:(4,5),8:(6,),9:(7,),10:(8,),11:(9,),12:(10,)}
                for (right,c,k,owner),area in totals.items():
                    if right==section and c==contest and k==kind:
                        for col,codes in owner_cols.items():
                            if owner in codes: vals[col-3]+=area
                for col in range(3,13):
                    ws.cell(row,col,round(sum(vals),2) if col==3 else round(vals[col-3],2))
                    ws.cell(row,col).number_format = NUMBER_FORMAT
    for col in range(3,13):
        owner_cols={4:(1,),5:(2,),6:(3,),7:(4,5),8:(6,),9:(7,),10:(8,),11:(9,),12:(10,)}
        amount = sum(r["area"] for r in records) if col==3 else sum(r["area"] for r in records if r["owner_type"] in owner_cols[col])
        ws.cell(6,col,round(amount,2))
        ws.cell(6,col).number_format = NUMBER_FORMAT

def _put_row(ws, row, values, decimal_columns=()):
    for col,value in enumerate(values,1):
        if col in decimal_columns and isinstance(value, (int, float)):
            value = round(value, 2)
        ws.cell(row,col,value)
        if col in decimal_columns and value is not None:
            ws.cell(row,col).number_format = NUMBER_FORMAT

def _extend_table(ws, data_start, signature_row, slots, record_count, columns):
    """Extend only the data section and leave every template style untouched."""
    extra = max(0, record_count - slots)
    if not extra:
        return
    last_row = ws.max_row
    merged_to_move = []
    for rng in list(ws.merged_cells.ranges):
        if rng.min_row >= signature_row:
            merged_to_move.append((rng.min_col, rng.min_row, rng.max_col, rng.max_row))
            ws.unmerge_cells(str(rng))
    row_dimensions = {
        row: (ws.row_dimensions[row].height, ws.row_dimensions[row].hidden, ws.row_dimensions[row].outlineLevel)
        for row in range(signature_row, last_row + 1)
    }
    ws.move_range("A%d:%s%d" % (signature_row, _column_letter(columns), last_row), rows=extra, cols=0)
    for row, values in row_dimensions.items():
        target = ws.row_dimensions[row + extra]
        target.height, target.hidden, target.outlineLevel = values
    for min_col, min_row, max_col, max_row in merged_to_move:
        ws.merge_cells(start_row=min_row + extra, start_column=min_col,
                       end_row=max_row + extra, end_column=max_col)
    sample_row = data_start + slots - 1
    sample_height = ws.row_dimensions[sample_row].height
    for row in range(signature_row, signature_row + extra):
        ws.row_dimensions[row].height = sample_height
        for col in range(1, columns + 1):
            source = ws.cell(sample_row, col)
            target = ws.cell(row, col)
            if source.has_style:
                target._style = copy(source._style)
            if source.number_format:
                target.number_format = source.number_format
            target.alignment = copy(source.alignment)
            target.protection = copy(source.protection)

def _column_letter(column):
    result = ""
    while column:
        column, remainder = divmod(column - 1, 26)
        result = chr(65 + remainder) + result
    return result
