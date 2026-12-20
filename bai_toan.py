# -*- coding: utf-8 -*-
"""
bai_toan.py
Mô tả bài toán cái túi 0/1 và các hàm dùng chung cho cả hai thuật toán:
  - tính tổng trọng lượng, tổng giá trị của một lời giải
  - sửa lời giải vượt sức chứa (repair)
  - đếm số lần đánh giá hàm mục tiêu (để so sánh công bằng)

Lời giải được biểu diễn bằng danh sách 0/1 có độ dài n:
  x[i] = 1 nghĩa là chọn món thứ i, x[i] = 0 nghĩa là không chọn.
"""


class BaiToanCaiTui:
    """Lưu dữ liệu của một bộ bài toán cái túi."""

    def __init__(self, ten, trong_luong, gia_tri, suc_chua, toi_uu=None, nguon=""):
        self.ten = ten
        self.trong_luong = list(trong_luong)   # w[i]
        self.gia_tri = list(gia_tri)           # v[i]
        self.suc_chua = suc_chua               # C
        self.toi_uu = toi_uu                   # giá trị tối ưu đã biết (nếu có)
        self.nguon = nguon
        self.n = len(trong_luong)

        # Thứ tự các món theo tỉ lệ giá trị/trọng lượng TĂNG dần.
        # Dùng cho bước sửa lời giải: món "kém hiệu quả" nhất bị bỏ trước.
        self.thu_tu_ti_le_tang = sorted(
            range(self.n), key=lambda i: self.gia_tri[i] / self.trong_luong[i]
        )


def tong_trong_luong(x, bai_toan):
    """Tổng trọng lượng các món được chọn."""
    tong = 0
    for i in range(bai_toan.n):
        if x[i] == 1:
            tong += bai_toan.trong_luong[i]
    return tong


def tong_gia_tri(x, bai_toan):
    """Tổng giá trị các món được chọn."""
    tong = 0
    for i in range(bai_toan.n):
        if x[i] == 1:
            tong += bai_toan.gia_tri[i]
    return tong


def sua_loi_giai(x, bai_toan):
    """
    Sửa lời giải vượt sức chứa: lần lượt bỏ các món đang được chọn
    có tỉ lệ giá trị/trọng lượng thấp nhất cho đến khi không còn vượt.
    Trả về một danh sách mới (không thay đổi x ban đầu).
    """
    x_moi = list(x)
    tl = tong_trong_luong(x_moi, bai_toan)
    if tl <= bai_toan.suc_chua:
        return x_moi
    for i in bai_toan.thu_tu_ti_le_tang:
        if x_moi[i] == 1:
            x_moi[i] = 0
            tl -= bai_toan.trong_luong[i]
            if tl <= bai_toan.suc_chua:
                break
    return x_moi


class HamMucTieu:
    """
    Hàm mục tiêu dùng chung cho hai thuật toán.
    Mỗi lần gọi danh_gia() được tính là 1 lần đánh giá.
    Lớp này cũng ghi lại lời giải tốt nhất và lịch sử hội tụ
    (giá trị tốt nhất sau mỗi lần đánh giá), nhờ vậy hai thuật toán
    được đo theo cùng một cách.
    """

    def __init__(self, bai_toan):
        self.bai_toan = bai_toan
        self.so_lan_danh_gia = 0
        self.gia_tri_tot_nhat = -1
        self.loi_giai_tot_nhat = None
        self.lich_su = []   # lich_su[t] = giá trị tốt nhất sau t+1 lần đánh giá

    def danh_gia(self, x):
        """Sửa lời giải (nếu cần), tính giá trị và cập nhật kết quả tốt nhất."""
        x_hop_le = sua_loi_giai(x, self.bai_toan)
        f = tong_gia_tri(x_hop_le, self.bai_toan)
        self.so_lan_danh_gia += 1
        if f > self.gia_tri_tot_nhat:
            self.gia_tri_tot_nhat = f
            self.loi_giai_tot_nhat = list(x_hop_le)
        self.lich_su.append(self.gia_tri_tot_nhat)
        return x_hop_le, f
