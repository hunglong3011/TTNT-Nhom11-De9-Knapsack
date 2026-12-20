# Đề tài 9: Ứng dụng thuật toán Simulated Annealing kết hợp Local Beam Search và Elephant Herding Optimization (EHO) cho bài toán cái túi (Knapsack problem)

Đồ án môn Trí tuệ Nhân tạo, Trường Công nghệ và Thiết kế, Đại học Kinh tế TP. Hồ Chí Minh.

Chương trình giải bài toán cái túi 0/1 bằng hai thuật toán được cài đặt từ đầu (không dùng thư viện thuật toán có sẵn):

- **SA \+ LBS**: Simulated Annealing kết hợp Local Beam Search thành một thuật toán duy nhất.  
- **EHO**: Elephant Herding Optimization (bản nhị phân dùng hàm sigmoid).

## **1\. Thành viên nhóm và phân công**

Nhóm 11, lớp 26C1INF50904201. Giảng viên: TS. Đặng Ngọc Hoàng Thành.

| Họ tên | MSSV |
| :---- | :---- |
| Nguyễn Hùng Long (nhóm trưởng) | 31221020421 |
| Nguyễn Kim Trinh | 33254020126 |
| Lê Thị Anh Thư | 33254020040 |
| Trần Xuân Ngọc | 31241027849 |

Phân công nhiệm vụ:

| Nhóm việc | Hạng mục (file / mục báo cáo) | Người phụ trách |
| :---- | :---- | :---- |
| Code | Bài toán, thủ tục sửa lời giải, hàm mục tiêu (`bai_toan.py`); đọc, ghi, sinh dữ liệu và quy hoạch động tính tối ưu (`du_lieu.py`) | Nguyễn Kim Trinh |
| Code | Cài đặt thuật toán SA+LBS (`sa_lbs.py`) | Lê Thị Anh Thư |
| Code | Cài đặt thuật toán EHO (`eho.py`) | Trần Xuân Ngọc |
| Code | Xây dựng giao diện Tkinter (`giao_dien.py`) | Nguyễn Hùng Long |
| Code | Chạy thực nghiệm 30 lần, thống kê, vẽ biểu đồ (`thuc_nghiem.py`) | Nguyễn Hùng Long |
| Báo cáo | Viết báo cáo Chương 1 (tổng quan) và Chương 4 (kết luận) | Nguyễn Kim Trinh |
| Báo cáo | Viết báo cáo 2.1, 2.2 (SA+LBS); tính tay lại ví dụ 2.5.1, mục 2.6 (so sánh hai thuật toán) | Lê Thị Anh Thư |
| Báo cáo | Viết báo cáo 2.3, 2.4 (EHO); tính tay lại ví dụ 2.5.2 | Trần Xuân Ngọc |
| Báo cáo | Viết báo cáo Chương 3 | Nguyễn Hùng Long |
| Hoàn thiện và nộp | Hoàn thiện tài liệu tham khảo, định dạng báo cáo và Phụ lục | Lê Thị Anh Thư |
| Hoàn thiện và nộp | Chạy Turnitin và sửa đoạn trùng | Nguyễn Kim Trinh |
| Hoàn thiện và nộp | Viết README (thành viên, phân công, hướng dẫn cài đặt và chạy) | Nguyễn Hùng Long |
| Hoàn thiện và nộp | Tạo repo GitHub, upload mã nguồn, chốt file PDF và nộp form | Nguyễn Hùng Long |
| Trình bày | Làm slide 1–2 (giới thiệu bài toán) | Nguyễn Hùng Long |
| Trình bày | Làm slide 3 (SA+LBS) và soạn câu hỏi đáp về SA+LBS | Lê Thị Anh Thư |
| Trình bày | Làm slide 4 (EHO) và soạn câu hỏi đáp về EHO | Trần Xuân Ngọc |
| Trình bày | Làm slide kết quả và kết luận (slide 5–7) \+ trình bày | Nguyễn Kim Trinh |

## **2\. Cấu trúc thư mục**

```
DoAn_De9_Knapsack/
├── bai_toan.py      # Mô tả bài toán, hàm sửa lời giải (repair), hàm mục tiêu có đếm số lần đánh giá
├── du_lieu.py       # Đọc/ghi/sinh dữ liệu, quy hoạch động để tính đáp án tối ưu
├── sa_lbs.py        # Thuật toán Simulated Annealing kết hợp Local Beam Search
├── eho.py           # Thuật toán Elephant Herding Optimization
├── thuc_nghiem.py   # Chạy thực nghiệm 30 lần, thống kê, vẽ biểu đồ
├── giao_dien.py     # Giao diện dạng form (Tkinter)
├── du_lieu/         # 7 bộ dữ liệu dạng JSON
├── ket_qua/         # Kết quả thực nghiệm (CSV và hình PNG)
├── requirements.txt
└── README.md
```

## **3\. Cài đặt**

Yêu cầu Python 3.9 trở lên.

```sh
pip install -r requirements.txt
```

&nbsp;

Thư viện `tkinter` đã có sẵn khi cài Python trên Windows và macOS (bản từ python.org). Trên Ubuntu/Debian cần cài thêm:

```sh
sudo apt install python3-tk
```

## **4\. Cách chạy**

**Giao diện (dùng để demo):**

```sh
python giao_dien.py
```

Các bước trên giao diện:

1. Chọn một bộ dữ liệu có sẵn, hoặc sinh bộ mới (nhập n và seed), mở file JSON, hoặc nhập tay.  
2. Chọn thuật toán: SA+LBS, EHO hoặc chạy cả hai để so sánh.  
3. Chỉnh tham số (có thể giữ mặc định) rồi bấm **CHẠY**.  
4. Xem bảng kết quả (tổng giá trị, tổng trọng lượng, sai lệch so với tối ưu, thời gian), danh sách món được chọn và biểu đồ hội tụ.

**Chạy lại toàn bộ thực nghiệm:**

```sh
python thuc_nghiem.py
```

Kết quả được ghi đè vào thư mục `ket_qua/`.

**Tạo lại 3 bộ dữ liệu tự sinh (n \= 20, 50, 100):**

```sh
python du_lieu.py
```

## **5\. Dữ liệu**

| Bộ | n | Nguồn |
| :---- | :---- | :---- |
| P01, P05, P07, P08 | 10, 8, 15, 24 | KNAPSACK\_01 dataset của J. Burkardt: [https\://people.math.sc.edu/Burkardt/datasets/knapsack\_01/knapsack\_01.html](https://people.math.sc.edu/Burkardt/datasets/knapsack_01/knapsack_01.html) (P07, P08 lấy từ Kreher & Stinson) |
| Sinh\_n20, Sinh\_n50, Sinh\_n100 | 20, 50, 100 | Tự sinh dạng tương quan yếu, seed \= 20, 50, 100; đáp án tối ưu tính bằng quy hoạch động |

Định dạng file JSON:

```json
{
 "ten": "P01",
 "suc_chua": 165,
 "trong_luong": [23, 31, ...],
 "gia_tri": [92, 57, ...],
 "toi_uu": 309
}
```

## **6\. Thiết lập thực nghiệm**

- Mỗi thuật toán chạy 30 lần trên mỗi bộ dữ liệu, seed từ 1 đến 30\.  
- Hai thuật toán dùng cùng ngân sách: 200 × n lần đánh giá hàm mục tiêu.  
- Tham số mặc định:  
  - SA \+ LBS: k \= 5, m \= 4 láng giềng mỗi trạng thái, T0 \= giá trị trung bình một món, T cuối \= T0 × 0,001.  
  - EHO: 5 thị tộc × 10 con voi, alpha \= 0,5, beta \= 0,1, vị trí trong khoảng \[−4, 4\].  
- Thử thêm một tham số trên bộ Sinh\_n100: độ rộng chùm k của SA \+ LBS (1, 5, 10\) và hệ số alpha của EHO (0,25; 0,5; 1,0).

## **7\. Các file kết quả**

| File | Nội dung |
| :---- | :---- |
| `chi_tiet_cac_lan_chay.csv` | Kết quả từng lần chạy (giá trị, trọng lượng, thời gian, món được chọn) |
| `thong_ke.csv` | Tốt nhất, trung bình, tệ nhất, độ lệch chuẩn, sai lệch %, số lần đạt tối ưu, thời gian |
| `hoi_tu_<bộ>.csv/.png` | Đường hội tụ trung bình 30 lần |
| `phan_bo_sai_lech.png` | Biểu đồ hộp sai lệch so với tối ưu |
| `thu_tham_so_sa_lbs.csv/.png`, `thu_tham_so_eho.csv/.png` | Kết quả thử tham số |

&nbsp;