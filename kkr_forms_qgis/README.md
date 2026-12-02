# KKR Đắk Lắk xuất biểu mẫu

## English summary

KKR DakLak Forms is a QGIS 3 plugin for exporting forest-inventory data from MapInfo TAB layers into the supplied Excel workbook. It preserves the workbook layout, looks up forest-status codes, and can calculate lot-level wood, bamboo and carbon stocks directly in the source TAB layer. See the Vietnamese instructions below for the supported fields and workflow.

Plugin QGIS xuất số liệu từ lớp MapInfo TAB đã nạp trong QGIS sang đúng bảy sheet của file mẫu: `B2`, `B3`, `B4`, `B7`, `B8`, `B9`, `B10`.

File `Bieu mau.xlsx` được đóng gói nguyên trạng trong plugin và dùng làm template mỗi lần xuất. Plugin chỉ ghi số liệu vào vùng dữ liệu, không dựng lại sheet, gộp ô, tiêu đề, phần ký tên hoặc định dạng của mẫu.

Tác giả plugin và thuộc tính tác giả của workbook xuất là `NDT`. Các ô diện tích và trữ lượng được làm tròn, hiển thị hai chữ số thập phân theo định dạng `#,##0.00`.

## Cài đặt

1. Trong QGIS chọn **Plugins → Manage and Install Plugins → Install from ZIP**.
2. Chọn file `kkr_forms_qgis_v1.3.1_qgis_repository.zip`.
3. Bật **KKR DakLak - Xuat bieu mau**.
4. Nạp file `.TAB` MapInfo. File `.DAT`, `.MAP`, `.ID`, `.IND` phải nằm cùng thư mục với `.TAB`.
5. Mở **Vector → Biểu mẫu KKR → Xuất biểu KKR Đắk Lắk**.

## Tính trữ lượng lô và cập nhật TAB

Trong cửa sổ plugin, dùng khối **Tính trữ lượng cho lô** để cập nhật trực tiếp ba trường:

- `mgolo = mgo × dtich`
- `mtnlo = mtn × dtich`
- `mcolo = mco × dtich`

Kết quả được lưu theo số chữ số thập phân của từng trường trong file TAB, để không làm thay đổi cấu trúc dữ liệu MapInfo. Với file mẫu: `mgolo` và `mcolo` lưu 1 chữ số, `mtnlo` lưu 3 chữ số thập phân. Bỏ chọn hoặc chọn tùy chọn **Chỉ tính các lô đang chọn** để áp dụng cho toàn bộ lớp hoặc phần đang chọn. Nếu plugin tự mở chế độ biên tập, nó lưu thẳng vào lớp MapInfo TAB; nếu lớp đã ở chế độ biên tập, bạn cần bấm **Lưu thay đổi** của QGIS sau khi tính.

## Dữ liệu đầu vào

Plugin dò các trường MapInfo chuẩn: `maldlr`, `dtich`, `mco`, `mcolo`, `mamdsd`, `dtuong`, `machur`, `quyensd`, `trchap`, `mgolo`, `mtnlo`, `sldlr`, `namtr`, `captuoi`, `nguoink`, `nggocrt`, `tk`, `khoanh`, `lo`, `xa`, `churung`.

Bảng mã gốc `Cac loai ma trong KKR DakLak.xlsx` được đóng gói kèm plugin. Sheet `PL1_TT16` tra 55 mã trạng thái và ký hiệu trạng thái rừng.

## Xuất biểu

Chọn lớp polygon, trường mã trạng thái, chủ rừng và nơi lưu file Excel. Có thể chỉ xuất các đối tượng đang chọn. Các biểu đều được chọn sẵn; bỏ chọn những biểu không cần rồi bấm **Xuất các biểu Excel**.

Nếu số lô, xã hoặc loài cây vượt số dòng trống của mẫu, plugin chèn dòng trước phần ký tên và ghi chú, đồng thời sao chép định dạng của dòng dữ liệu mẫu.

## Lưu ý

- B7 để trống tổng diện tích tự nhiên và tỷ lệ che phủ vì lớp TAB không có diện tích hành chính làm mẫu số.
- B10 phân nhóm tình trạng sử dụng từ `quyensd` mã 1–4; phân nhóm chủ rừng dùng `dtuong` mã 1–10.
- B3 phân biệt trồng mới, trồng lại và tái sinh từ `nggocrt` mã 1, 2, 3.
- B2 ghi trạng thái tranh chấp theo 0/1. Giá trị `trchap=2` của lớp KKR mẫu được hiểu là 0, không tranh chấp.
- Mã trạng thái không có trong bảng mã vẫn được giữ ở B2 và được báo khi xuất; plugin không tự gán các mã đó vào dòng tổng hợp.
