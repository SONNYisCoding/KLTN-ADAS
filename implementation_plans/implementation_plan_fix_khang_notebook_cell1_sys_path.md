# Kế hoạch Thực hiện: Khắc phục triệt để lỗi ModuleNotFoundError 'adas_baselines' từ Cell 1 Master Notebook Khang

## 1. Mục tiêu
Cập nhật Cell 1 trong tài liệu hướng dẫn Master Notebook của Khang (`reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md`) để bổ sung đường dẫn `src` vào `sys.path` của Jupyter Kernel ngay tại bước thiết lập môi trường, giúp Kernel nhận diện package `adas_baselines` tức thì mà không bị lỗi `ModuleNotFoundError` khi chạy Cell 3.

## 2. Các tệp tin tác động
- `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md`: Cập nhật mục `# 6` của `[CELL 1]`.

## 3. Nội dung điều chỉnh
Tại Cell 1, sau khi `%cd {WORKSPACE}`, bổ sung:
```python
src_path = os.path.join(WORKSPACE, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)
```
giữ nguyên `!pip install -e . -q` để phục vụ các tiến trình con CLI/pytest.

## 4. Xác minh
Kiểm tra lại nội dung sửa đổi đảm bảo tính toàn vẹn cú pháp và giải thích rõ ràng vai trò của `sys.path.insert`.
