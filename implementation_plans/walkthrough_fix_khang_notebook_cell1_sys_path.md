# Báo cáo Thực hiện (Walkthrough): Cập nhật Cell 1 Master Notebook Khang

## 1. Tóm tắt thay đổi
Đã cập nhật mục `# 6` của **Cell 1** trong tài liệu hướng dẫn Master Notebook Khang ([CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md)).

## 2. Chi tiết điều chỉnh code
Trong khối code Cell 1:
```python
# 6. Đổi working directory, nạp module vào sys.path của Kernel và cài đặt package editable cho Subshell
%cd {WORKSPACE}
src_path = os.path.join(WORKSPACE, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

!pip install -e . -q
print("🎉 Môi trường và Dữ liệu Khang đã sẵn sàng 100% để thực thi!")
```

## 3. Hiệu quả kỹ thuật
1. **Khắc phục triệt để lỗi import:** Kernel Python đang chạy lập tức nhận biết thư mục package `src/adas_baselines` thông qua `sys.path.insert(0, src_path)`. Do đó, tại **Cell 3**, câu lệnh `from adas_baselines.depth.external import load_depth_spec` được thực thi trơn tru mà không cần khởi động lại Kernel.
2. **Bảo toàn khả năng chạy Subprocess:** Lệnh `!pip install -e . -q` vẫn được duy trì nguyên vẹn để phục vụ các câu lệnh chạy bằng tiến trình con bên ngoài (như pytest trong **Cell 2**).
3. **Giữ nguyên trạng các Cell tiếp theo:** Toàn bộ code của Cell 2 đến Cell 7 không bị thay đổi, giữ nguyên tính sạch sẽ và đúng theo contract ban đầu của dự án.
