# -*- coding: utf-8 -*-
"""
du_lieu.py
Đọc / ghi / sinh các bộ dữ liệu cái túi và tính đáp án tối ưu bằng
quy hoạch động (chỉ dùng làm thước đo, không phải thuật toán so sánh).
"""

import json
import os
import random

from bai_toan import BaiToanCaiTui

THU_MUC_DU_LIEU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "du_lieu")


def doc_du_lieu(duong_dan):
    """Đọc một bộ dữ liệu từ file JSON."""
    with open(duong_dan, "r", encoding="utf-8") as f:
        d = json.load(f)
    return BaiToanCaiTui(
        ten=d["ten"],
        trong_luong=d["trong_luong"],
        gia_tri=d["gia_tri"],
        suc_chua=d["suc_chua"],
        toi_uu=d.get("toi_uu"),
        nguon=d.get("nguon", ""),
    )


def luu_du_lieu(bai_toan, duong_dan, nghiem_toi_uu=None):
    """Ghi một bộ dữ liệu ra file JSON."""
    d = {
        "ten": bai_toan.ten,
        "nguon": bai_toan.nguon,
        "suc_chua": bai_toan.suc_chua,
        "trong_luong": bai_toan.trong_luong,
        "gia_tri": bai_toan.gia_tri,
        "toi_uu": bai_toan.toi_uu,
    }
    if nghiem_toi_uu is not None:
        d["nghiem_toi_uu"] = nghiem_toi_uu
    with open(duong_dan, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def danh_sach_bo_du_lieu():
    """Trả về danh sách tên file .json trong thư mục du_lieu."""
    ten_file = [f for f in os.listdir(THU_MUC_DU_LIEU) if f.endswith(".json")]
    return sorted(ten_file)


def sinh_du_lieu(n, seed, ten=None):
    """
    Sinh ngẫu nhiên một bộ dữ liệu n món (có seed cố định để lặp lại được).
    Kiểu "tương quan yếu" (weakly correlated) theo Pisinger (2005):
      - trọng lượng w[i] ngẫu nhiên trong [1, 100]
      - giá trị v[i] = w[i] + số ngẫu nhiên trong [-10, 10] (ít nhất là 1)
      - sức chứa C = một nửa tổng trọng lượng
    """
    rng = random.Random(seed)
    trong_luong = []
    gia_tri = []
    for _ in range(n):
        w = rng.randint(1, 100)
        v = max(1, w + rng.randint(-10, 10))
        trong_luong.append(w)
        gia_tri.append(v)
    suc_chua = sum(trong_luong) // 2
    if ten is None:
        ten = "Sinh_n%d_seed%d" % (n, seed)
    bai_toan = BaiToanCaiTui(ten, trong_luong, gia_tri, suc_chua,
                             nguon="Tự sinh (tương quan yếu), seed = %d" % seed)
    return bai_toan


def quy_hoach_dong(bai_toan):
    """
    Tính đáp án tối ưu bằng quy hoạch động.
    bang[c] = giá trị lớn nhất đạt được với sức chứa c.
    Trả về (giá trị tối ưu, lời giải tối ưu dạng 0/1).
    Chỉ dùng khi sức chứa không quá lớn.
    """
    n = bai_toan.n
    C = bai_toan.suc_chua
    w = bai_toan.trong_luong
    v = bai_toan.gia_tri
    bang = [0] * (C + 1)
    # chon[i][c] = True nếu món i được chọn khi xét sức chứa c
    chon = [[False] * (C + 1) for _ in range(n)]
    for i in range(n):
        for c in range(C, w[i] - 1, -1):
            if bang[c - w[i]] + v[i] > bang[c]:
                bang[c] = bang[c - w[i]] + v[i]
                chon[i][c] = True
    # Truy vết ngược để lấy lời giải
    x = [0] * n
    c = C
    for i in range(n - 1, -1, -1):
        if chon[i][c]:
            x[i] = 1
            c -= w[i]
    return bang[C], x


def co_the_dung_quy_hoach_dong(bai_toan, gioi_han=20_000_000):
    """Kiểm tra kích thước bảng n x C có đủ nhỏ để chạy quy hoạch động không."""
    return bai_toan.n * (bai_toan.suc_chua + 1) <= gioi_han


def tao_cac_bo_tu_sinh():
    """Tạo 3 bộ tự sinh n = 20, 50, 100 (seed cố định) và lưu vào thư mục du_lieu."""
    cac_bo = [(20, 20), (50, 50), (100, 100)]   # (n, seed)
    for n, seed in cac_bo:
        bt = sinh_du_lieu(n, seed, ten="Sinh_n%d" % n)
        toi_uu, nghiem = quy_hoach_dong(bt)
        bt.toi_uu = toi_uu
        luu_du_lieu(bt, os.path.join(THU_MUC_DU_LIEU, bt.ten + ".json"), nghiem)
        print("Đã tạo", bt.ten, "- sức chứa", bt.suc_chua, "- tối ưu (DP)", toi_uu)


if __name__ == "__main__":
    tao_cac_bo_tu_sinh()
