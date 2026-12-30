# KKR DakLak Forms

## Công cụ hỗ trợ kiểm kê rừng v2.4.5

[Tải bản cài ZIP](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/forest_lot_editor.2.4.5.zip) · [Kho cập nhật KKR Đắk Lắk Updates](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml)

Trong QGIS, mở **Trình quản lý phần mở rộng → Thiết lập → Thêm**. Đặt tên kho là **KKR Đắk Lắk Updates** và dán địa chỉ sau vào ô URL.

```text
https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml
```

Tìm **Công cụ hỗ trợ kiểm kê rừng** để cài đặt hoặc nâng cấp. Nếu đã thêm kho, chỉ cần tải lại danh sách và chọn nâng cấp.

### Trích lục

Nhấn logo Kiểm lâm và mở tab **Trích lục** bên cạnh **Xuất biểu KKR**. Chọn lớp ranh, bấm **Chọn trên bản đồ** rồi đánh dấu một hoặc nhiều vùng. Tích các lớp vùng, đường hoặc điểm cần trích và bấm **Xem trước**. Khi đổi vùng chọn, hãy xem trước lại.

Chọn lớp tạm, MapInfo TAB 15 hoặc GeoPackage rồi bấm **Tạo lớp mới**. Tiến trình, nút **Hủy** và kết quả hiển thị ngay trong tab. Công cụ giữ phần nằm trong ranh và giữ nguyên lớp nguồn. Hãy lưu lớp tạm trước khi đóng QGIS nếu cần giữ kết quả.

### Chế độ bắt điểm Topo

Bật **Chế độ bắt điểm Topo** để bắt điểm vào đỉnh và cạnh trong phạm vi 10 pixel, chỉnh sửa đỉnh chung và tránh chồng lấn trên lớp hiện tại. Dùng **Sửa thuộc tính lô** để cập nhật các lô đang chọn hoặc cả lớp.

### Diện tích phẳng khi trích lục

Tùy chọn **Tính lại diện tích phẳng vào dtich (ha)** được bật sẵn cho lớp vùng. Công cụ tính diện tích từng vùng sau khi trích và làm tròn đến **2 chữ số thập phân** trước khi ghi vào `dtich`. Tổng trong bảng xem trước bằng tổng các giá trị đã làm tròn. Vùng nhỏ hơn 50 m² vẫn được giữ với diện tích 0,00 ha. Đường và điểm vẫn được trích bình thường.

Với lớp có tọa độ kinh, vĩ độ, chọn hệ phẳng phù hợp để đo. Mặc định cho Đắk Lắk là VN-2000 (EPSG:9218). Khi giữ thuộc tính, trữ lượng và tọa độ vẫn là giá trị của lô gốc. Nếu cần trữ lượng cho phần đã cắt, hãy tính lại trên lớp kết quả trước khi xuất biểu.

Trong **Cấu hình trường** và **Sửa thuộc tính lô**, `ngsinh` là **Tình trạng nguyên sinh**. Công cụ không còn tự ghép `ngay_sinh` hoặc `namsinh` vào trường này.

## Release notes

- **2.4.5** — Moved the Clip tool into the main plugin panel. Select boundaries on the map, preview results and create layers in the same tab. Progress, cancellation and messages now appear inline.
- **2.4.4** — Removed the Attribute Painter and renamed Standard Digitizing to Topology Snapping. The quick toolbar now contains only the snapping and lot label controls. Vertex and segment snapping still use a 10-pixel tolerance.
- **2.4.3** — Corrected the ngsinh label to refer to primary forest status. Moved Clip to the main tool row and rounded each output polygon's area to 0.01 ha.
- **2.4.2** — Added planar area calculations for clipped polygons. The plugin writes hectares to dtich and shows totals by layer. Stock and coordinate attributes remain unchanged.
- **2.4.1** — Added geometry-based clipping for polygons, lines and points. Keep the original attributes or retain only the geometry and ID_GOC. Clipping skips forest inventory field checks and recalculation.
- **2.4.0** — Added clipping of multiple polygon, line and point layers to selected boundaries. Preview results and create temporary layers, MapInfo TAB files or a GeoPackage. Source layers stay unchanged.
- **2.3.0** — Added attribute editing for selected lots or the entire layer. Preview old and new values and undo a batch before saving. Added TCVN3 support and synchronization of forest status codes and stock values.
- **2.2.2** — Changed the plugin's display name to Forest Inventory Support Tools in Vietnamese.
- **2.2.1** — Kept a single forestry emblem on the toolbar. KKR report export is available from the editor panel and the Vector menu.
- **2.2.0** — Added a KKR export tab that uses the editor's current layer. Fixed a ZIP installation issue that caused QGIS to load the kkr_forms subfolder as a separate plugin.
- **2.1.0** — Integrated the Dak Lak KKR report exporter 2.0.4 into Forest Lot Editor 2.0.1.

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
