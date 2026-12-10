# Ghi chú cho Hiếu: số liệu và gợi ý viết Q5–Q6 (#5)

Tệp này gom số liệu đã chạy lại để Hiếu tự viết nhận xét, kết luận và phản tư. Đây không phải bài viết mẫu.
Mọi số dưới đây lấy từ notebook 07–08 trên nhánh `feat/q5-q6-hieu`.
Xoá tệp này trước khi nộp nếu nhóm không muốn giữ.

## Các vị trí cần tự viết

| Vị trí | Nội dung |
|---|---|
| `scripts/build_nb_analysis.py`, ô `## Kết luận` của Q5 | `[TODO: Hiếu tự viết nhận xét và kết luận Q5]` |
| `scripts/build_nb08.py`, ô `## 6. Kết luận` | `[TODO: Hiếu tự viết nhận xét và kết luận Q6]` |
| `reports/report.md`, mục Q5 và Q6 | Hai TODO tương ứng |
| `reports/report.md` và notebook 09, mục `#### Hiếu · 24127169` | Phản tư cá nhân |
| `LLM_USAGE.md` | Một dòng nhật ký cho phần Hiếu làm |

Sau khi sửa hai script, chạy lại:

```bash
python scripts/build_nb_analysis.py
python scripts/build_nb08.py
python scripts/run_nb.py notebooks/07_q5_skills.ipynb notebooks/08_q6_salary_prediction.ipynb notebooks/09_summary_reflection.ipynb
python scripts/build_slides.py
python -m pytest -q
```

`build_nb_analysis.py` sinh lại cả notebook 03–07. Chỉ commit các notebook có thay đổi nội dung.
Phản tư trong notebook 09 được sửa trực tiếp trong tệp `.ipynb`.

## Q5: số liệu chính

| Kỹ năng | Trong cùng ngành (triệu, CI95) | n | Ngành × kinh nghiệm, ngưỡng 20 (CI95) | Số ô | Tin có kỹ năng trong các ô |
|---|---|---:|---|---:|---:|
| SQL | +7,2 (5,8…9,0) | 224 | +4,70 (1,13…6,80) | 2 | 136 |
| Python | +6,2 (4,1…10,3) | 103 | +5,80 (3,05…7,75) | 2 | 65 |
| JavaScript | +5,5 (2,5…8,0) | 123 | +3,11 (0,09…6,66) | 2 | 83 |
| Canva | −1,9 (−2,2…−1,4) | 701 | −2,20 (−2,59…−1,32) | 7 | 565 |
| CapCut | −1,4 (−1,7…−1,0) | 878 | −0,99 (−1,79…−0,69) | 7 | 770 |

- Hai ô của SQL, Python và JavaScript đều là CNTT · 1–2 năm và CNTT · 3–5 năm.
- 13 kỹ năng có CI95 trong ngành hoàn toàn dương.
- Kỹ năng phổ biến nhất là Excel/tin học văn phòng, phần mềm kế toán/MISA và AutoCAD.
- 25/32 nhóm kỹ năng có ít nhất 100 tin lương hợp lệ.
- 58,9% tin nhận diện được ít nhất một nhóm kỹ năng, trong khi 87,3% tin có liệt kê kỹ năng.

Câu hỏi gợi ý khi viết:

1. Vì sao so trong cùng ngành thay vì so thô? Lấy SQL làm ví dụ.
2. Khi cố định thêm kinh nghiệm, ba kỹ năng lập trình chỉ còn tin CNTT. Kết luận nào vẫn đứng được, kết luận nào nên nói nhẹ đi?
3. Canva và CapCut âm có nghĩa là học Canva làm giảm lương không? Kỹ năng này thường đi với loại vị trí nào?
4. Regex chỉ nhận diện 58,9% tin. Điều này ảnh hưởng đến kết luận ra sao?

## Q6: số liệu chính

| Mô hình | MAE | RMSE | R² |
|---|---:|---:|---:|
| Baseline (trung vị) | 5,760 | 11,565 | −0,036 |
| Ridge | 3,991 | 9,303 | 0,330 |
| HGB | 4,229 | 9,755 | 0,263 |

- Chia train/test theo nhóm văn bản: 20.643/5.153 tin, 0 văn bản trùng. Siêu tham số chọn bằng GroupKFold 5-fold trên train. Ridge được chọn theo CV trước khi mở test.
- Bỏ 25 tin test có ghi số tiền trong văn bản: Ridge MAE 3,937.
- Permutation importance (Ridge): văn bản 0,173; số tháng kinh nghiệm 0,035; loại hợp đồng 0,011.
- Theo khoảng lương: dưới 10 triệu MAE 2,46, thiên lệch +1,80; 25–50 triệu MAE 9,99, thiên lệch −8,13; trên 50 triệu (59 tin) MAE 59,00, thiên lệch −41,08.
- Tám sai số lớn nhất đều là dự đoán thấp: sales/BĐS, trưởng nhóm kinh doanh, phó phòng, bác sĩ phẫu thuật thẩm mỹ.

Câu hỏi gợi ý khi viết:

1. Ridge giảm 31% MAE so với baseline. Với ứng viên, sai số khoảng 4 triệu/tháng có đủ dùng để tham khảo không?
2. Vì sao mô hình dự đoán thấp ở tin lương cao? Liên hệ với mục tiêu log và hoa hồng trong tin sales.
3. Vì sao chia theo nhóm văn bản quan trọng với dữ liệu có tin đăng lại?
4. Mô hình có dùng được cho tin "Thoả thuận" không? Liên hệ với kết quả Q3.

## Ghi chú kỹ thuật cho PR

- Câu nối cuối Q2 đã sửa cho khớp Q5: ước lượng chính so trong cùng ngành, kinh nghiệm được kiểm tra ở phần độ nhạy.
- Q5 có thêm ô "Cỡ mẫu của ước lượng ngành × kinh nghiệm" với CI95 bootstrap và danh sách ô.
- Lần chạy lại cho HGB MAE 4,229 thay vì 4,213 (RMSE 9,755 thay vì 9,752). Mã mô hình không đổi; hai lần chạy liên tiếp trên máy này cho cùng 4,229. Báo cáo và slide đã cập nhật theo số mới. Ridge và baseline không đổi.
