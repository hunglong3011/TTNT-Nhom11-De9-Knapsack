# -*- coding: utf-8 -*-
"""
sa_lbs.py
Thuật toán Simulated Annealing KẾT HỢP Local Beam Search (SA + LBS)
cho bài toán cái túi 0/1.

Ý tưởng kết hợp (một thuật toán duy nhất):
  - Phần Local Beam Search: luôn giữ k trạng thái (chùm - beam). Mỗi vòng,
    sinh m láng giềng cho MỖI trạng thái, gộp tất cả láng giềng lại rồi
    chọn ra k trạng thái cho vòng sau, ưu tiên láng giềng tốt nhất.
  - Phần Simulated Annealing: khi xét một láng giềng để đưa vào chùm,
    nếu nó tốt hơn (hoặc bằng) trạng thái cha thì nhận ngay; nếu kém hơn
    thì chỉ nhận với xác suất exp(delta / T). Nhiệt độ T giảm dần theo
    lịch làm nguội hình học T = T * he_so_lam_nguoi.
  - Nếu chưa đủ k láng giềng được nhận, giữ lại các trạng thái cũ tốt nhất.
"""

import math
import random

from bai_toan import HamMucTieu


def sinh_lang_gieng(x, rng):
    """Sinh một láng giềng bằng cách đảo 1 bit ngẫu nhiên (chọn <-> bỏ một món)."""
    y = list(x)
    i = rng.randrange(len(y))
    y[i] = 1 - y[i]
    return y


def chap_nhan(delta, T, rng):
    """Quy tắc chấp nhận của SA (bài toán cực đại hóa)."""
    if delta >= 0:
        return True
    return rng.random() < math.exp(delta / T)


def sa_lbs(bai_toan, k=5, so_lang_gieng=4, T0=None, ti_le_T_cuoi=0.001,
           ngan_sach=10000, seed=None):
    """
    Chạy SA + LBS.
      k              : số trạng thái trong chùm (beam width)
      so_lang_gieng  : số láng giềng sinh cho mỗi trạng thái trong một vòng (m)
      T0             : nhiệt độ ban đầu; nếu None thì lấy bằng giá trị trung bình
                       của một món
      ti_le_T_cuoi   : nhiệt độ cuối = T0 * ti_le_T_cuoi
      ngan_sach      : số lần đánh giá hàm mục tiêu tối đa
      seed           : hạt giống ngẫu nhiên để lặp lại kết quả
    Trả về đối tượng HamMucTieu (chứa lời giải tốt nhất và lịch sử hội tụ).
    """
    rng = random.Random(seed)
    ham = HamMucTieu(bai_toan)
    n = bai_toan.n

    # Nhiệt độ ban đầu mặc định: giá trị trung bình của một món.
    # Khi đó, bỏ một món "trung bình" (delta = -T0) có xác suất được nhận là e^-1 ~ 0.37.
    if T0 is None:
        T0 = sum(bai_toan.gia_tri) / n
    T_cuoi = T0 * ti_le_T_cuoi

    # Hệ số làm nguội: chọn sao cho T giảm từ T0 về T_cuoi đúng lúc hết ngân sách.
    so_vong = max(1, (ngan_sach - k) // (k * so_lang_gieng))
    he_so_lam_nguoi = (T_cuoi / T0) ** (1.0 / so_vong)

    # Bước 1: khởi tạo k trạng thái ngẫu nhiên
    chum = []   # mỗi phần tử là (giá trị, lời giải)
    for _ in range(k):
        x = [rng.randint(0, 1) for _ in range(n)]
        x, f = ham.danh_gia(x)
        chum.append((f, x))

    T = T0
    # Bước 2: lặp cho đến khi hết ngân sách
    while ham.so_lan_danh_gia < ngan_sach:
        # 2a. Sinh láng giềng cho tất cả trạng thái trong chùm
        ung_vien = []   # (giá trị con, lời giải con, giá trị cha)
        for f_cha, x_cha in chum:
            for _ in range(so_lang_gieng):
                if ham.so_lan_danh_gia >= ngan_sach:
                    break
                y = sinh_lang_gieng(x_cha, rng)
                y, f_y = ham.danh_gia(y)
                ung_vien.append((f_y, y, f_cha))

        # 2b. Xét các láng giềng từ tốt đến kém (tinh thần Local Beam Search)
        ung_vien.sort(key=lambda u: u[0], reverse=True)
        chum_moi = []
        da_co = set()   # tránh trùng lời giải trong chùm
        for f_y, y, f_cha in ung_vien:
            if len(chum_moi) == k:
                break
            if tuple(y) in da_co:
                continue
            # 2c. Quy tắc chấp nhận của Simulated Annealing
            if chap_nhan(f_y - f_cha, T, rng):
                chum_moi.append((f_y, y))
                da_co.add(tuple(y))

        # 2d. Nếu chưa đủ k trạng thái, giữ lại trạng thái cũ tốt nhất
        chum.sort(key=lambda u: u[0], reverse=True)
        for f, x in chum:
            if len(chum_moi) == k:
                break
            if tuple(x) not in da_co:
                chum_moi.append((f, x))
                da_co.add(tuple(x))
        # Trường hợp hiếm: vẫn thiếu do trùng nhau -> chép trạng thái tốt nhất
        while len(chum_moi) < k:
            chum_moi.append(chum[0])

        chum = chum_moi
        # 2e. Làm nguội
        T = T * he_so_lam_nguoi

    return ham
