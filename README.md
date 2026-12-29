# KKR DakLak Forms

## Công cụ hỗ trợ kiểm kê rừng v2.4.0

[Tải bản cài ZIP](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/forest_lot_editor.2.4.0.zip) · [Kho cập nhật KKR Đắk Lắk Updates](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml)

Trong QGIS, mở **Trình quản lý phần mở rộng → Thiết lập → Thêm**. Đặt tên kho là **KKR Đắk Lắk Updates** và dán địa chỉ sau vào ô URL.

```text
https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml
```

Tìm **Công cụ hỗ trợ kiểm kê rừng** để cài đặt hoặc nâng cấp. Nếu đã thêm kho, chỉ cần tải lại danh sách và chọn nâng cấp.

Để **Trích lục**, chọn một hoặc nhiều vùng trên lớp ranh, nhấn logo Kiểm lâm và mở **Trích lục**. Tích các lớp vùng, đường hoặc điểm rồi bấm **Xem trước → Tạo lớp mới**. Công cụ giữ phần trong ranh và giữ nguyên lớp nguồn. Lớp tạm sẽ mất khi đóng QGIS. Chọn MapInfo TAB 15 hoặc GeoPackage để lưu lâu dài.

## Hợp phần xuất biểu KKR độc lập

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
