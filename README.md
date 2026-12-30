# KKR DakLak Forms

## Công cụ hỗ trợ kiểm kê rừng v2.4.4

[Tải bản cài ZIP](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/forest_lot_editor.2.4.4.zip) · [Kho cập nhật KKR Đắk Lắk Updates](https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml)

Trong QGIS, mở **Trình quản lý phần mở rộng → Thiết lập → Thêm**. Đặt tên kho là **KKR Đắk Lắk Updates** và dán địa chỉ sau vào ô URL.

```text
https://raw.githubusercontent.com/the132584/kkr-forms-qgis/main/plugins.xml
```

Tìm **Công cụ hỗ trợ kiểm kê rừng** để cài đặt hoặc nâng cấp. Nếu đã thêm kho, chỉ cần tải lại danh sách và chọn nâng cấp.

Để **Trích lục**, chọn một hoặc nhiều vùng trên lớp ranh, nhấn logo Kiểm lâm rồi chọn **Trích lục** cạnh **Xuất biểu KKR**, cùng hàng với **Cắt lô** và **Gộp lô**. Tích các lớp vùng, đường hoặc điểm rồi bấm **Xem trước → Tạo lớp mới**. Công cụ giữ phần trong ranh và giữ nguyên lớp nguồn. Lớp tạm sẽ mất khi đóng QGIS. Chọn MapInfo TAB 15 hoặc GeoPackage để lưu lâu dài.

### Chế độ bắt điểm Topo

Từ bản 2.4.4, nút **Số hóa chuẩn** được đổi tên thành **Chế độ bắt điểm Topo**. Khi bật chế độ này, QGIS bắt điểm vào đỉnh và cạnh trong phạm vi 10 pixel, cho phép chỉnh sửa đỉnh chung và tránh chồng lấn trên lớp hiện tại. Nút **Hút thuộc tính** đã được gỡ. Bạn vẫn có thể dùng **Sửa thuộc tính lô** để cập nhật các lô đang chọn hoặc cả lớp.

### Diện tích phẳng khi trích lục

Tùy chọn **Tính lại diện tích phẳng vào dtich (ha)** được bật sẵn cho lớp vùng. Công cụ tính diện tích từng vùng sau khi trích và làm tròn đến **2 chữ số thập phân** trước khi ghi vào `dtich`. Tổng trong bảng xem trước bằng tổng các giá trị đã làm tròn. Vùng nhỏ hơn 50 m² vẫn được giữ với diện tích 0,00 ha. Đường và điểm vẫn được trích bình thường.

Với lớp có tọa độ kinh, vĩ độ, chọn hệ phẳng phù hợp để đo. Mặc định cho Đắk Lắk là VN-2000 (EPSG:9218). Khi giữ thuộc tính, trữ lượng và tọa độ vẫn là giá trị của lô gốc. Nếu cần trữ lượng cho phần đã cắt, hãy tính lại trên lớp kết quả trước khi xuất biểu.

Trong **Cấu hình trường** và **Sửa thuộc tính lô**, `ngsinh` là **Tình trạng nguyên sinh**. Công cụ không còn tự ghép `ngay_sinh` hoặc `namsinh` vào trường này.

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
