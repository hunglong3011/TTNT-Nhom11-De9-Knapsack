# -*- coding: utf-8 -*-
"""
eho.py
Thuật toán Elephant Herding Optimization (EHO) cho bài toán cái túi 0/1,
cài đặt theo Slowik (2021), chương 12 (Meena, Yang & Slowik):
  - Toán tử cập nhật thị tộc (clan updating), công thức (12.1)-(12.3)
  - Toán tử tách đàn (separating), công thức (12.4)

EHO gốc làm việc trên số thực. Để dùng cho bài toán cái túi, mỗi con voi
có một vị trí thực p (n chiều) và được chuyển sang lời giải nhị phân bằng
hàm sigmoid: x[d] = 1 nếu rand < 1 / (1 + e^(-p[d])), ngược lại x[d] = 0.
Lời giải nhị phân sau đó được sửa (repair) giống như ở SA + LBS.
"""

import math
import random

from bai_toan import HamMucTieu


def sigmoid(z):
    """Hàm sigmoid S(z) = 1 / (1 + e^-z)."""
    return 1.0 / (1.0 + math.exp(-z))


def nhi_phan_hoa(p, rng):
    """Chuyển vị trí thực p thành lời giải 0/1 bằng sigmoid."""
    x = []
    for z in p:
        if rng.random() < sigmoid(z):
            x.append(1)
        else:
            x.append(0)
    return x


def gioi_han(z, can_duoi, can_tren):
    """Giữ giá trị trong khoảng [can_duoi, can_tren]."""
    return max(can_duoi, min(can_tren, z))


def eho(bai_toan, so_thi_toc=5, so_voi_moi_toc=10, alpha=0.5, beta=0.1,
        can_duoi=-4.0, can_tren=4.0, ngan_sach=10000, seed=None):
    """
    Chạy EHO.
      so_thi_toc      : số thị tộc (clan)
      so_voi_moi_toc  : số con voi trong mỗi thị tộc (n_c)
      alpha           : hệ số ảnh hưởng của voi đầu đàn (matriarch), trong [0, 1]
      beta            : hệ số ảnh hưởng của tâm thị tộc lên voi đầu đàn, trong [0, 1]
      can_duoi, can_tren : giới hạn của mỗi tọa độ vị trí thực
      ngan_sach       : số lần đánh giá hàm mục tiêu tối đa
      seed            : hạt giống ngẫu nhiên
    Trả về đối tượng HamMucTieu (chứa lời giải tốt nhất và lịch sử hội tụ).
    """
    rng = random.Random(seed)
    ham = HamMucTieu(bai_toan)
    n = bai_toan.n

    # vi_tri[c][j]  : vị trí thực của voi j trong thị tộc c
    # do_thich[c][j]: giá trị (fitness) của lời giải tương ứng
    vi_tri = []
    do_thich = []

    # Bước 1: khởi tạo ngẫu nhiên vị trí cho tất cả các con voi
    for c in range(so_thi_toc):
        vi_tri.append([])
        do_thich.append([])
        for j in range(so_voi_moi_toc):
            p = [can_duoi + (can_tren - can_duoi) * rng.random() for _ in range(n)]
            x = nhi_phan_hoa(p, rng)
            x, f = ham.danh_gia(x)
            vi_tri[c].append(p)
            do_thich[c].append(f)

    # Bước 2: lặp qua các thế hệ cho đến khi hết ngân sách
    while ham.so_lan_danh_gia < ngan_sach:
        for c in range(so_thi_toc):
            if ham.so_lan_danh_gia >= ngan_sach:
                break
            dt = do_thich[c]
            j_tot = dt.index(max(dt))     # voi đầu đàn (tốt nhất thị tộc)
            j_kem = dt.index(min(dt))     # voi đực (kém nhất thị tộc)
            p_tot = vi_tri[c][j_tot]

            # Tâm của thị tộc, công thức (12.3)
            tam = [0.0] * n
            for p in vi_tri[c]:
                for d in range(n):
                    tam[d] += p[d]
            tam = [t / so_voi_moi_toc for t in tam]

            vi_tri_moi = []
            for j in range(so_voi_moi_toc):
                p = vi_tri[c][j]
                if j == j_tot:
                    # Voi đầu đàn: công thức (12.2)  p_moi = beta * tam
                    p_moi = [beta * tam[d] for d in range(n)]
                elif j == j_kem:
                    # Toán tử tách đàn: công thức (12.4)
                    p_moi = [can_duoi + rng.random() * (can_tren - can_duoi + 1)
                             for d in range(n)]
                else:
                    # Voi thường: công thức (12.1)
                    p_moi = [p[d] + alpha * (p_tot[d] - p[d]) * rng.random()
                             for d in range(n)]
                p_moi = [gioi_han(z, can_duoi, can_tren) for z in p_moi]
                vi_tri_moi.append(p_moi)

            # Đánh giá các con voi mới của thị tộc c
            for j in range(so_voi_moi_toc):
                if ham.so_lan_danh_gia >= ngan_sach:
                    break   # hết ngân sách: các con voi chưa đánh giá giữ nguyên
                x = nhi_phan_hoa(vi_tri_moi[j], rng)
                x, f = ham.danh_gia(x)
                vi_tri[c][j] = vi_tri_moi[j]
                do_thich[c][j] = f

    # Lời giải tốt nhất từ trước đến nay được HamMucTieu lưu lại
    # (giống việc "giữ lại con voi tốt nhất" trong mã nguồn của Slowik).
    return ham
