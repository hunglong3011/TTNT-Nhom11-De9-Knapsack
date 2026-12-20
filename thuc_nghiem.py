# -*- coding: utf-8 -*-
"""
thuc_nghiem.py
Chạy toàn bộ thực nghiệm so sánh SA + LBS và EHO, lưu kết quả ra CSV và hình PNG
trong thư mục ket_qua.

  - Mỗi thuật toán chạy 30 lần trên mỗi bộ dữ liệu (seed 1..30).
  - Hai thuật toán dùng CÙNG ngân sách: 200 x n lần đánh giá hàm mục tiêu.
  - Thử thêm 1 tham số cho mỗi thuật toán trên bộ Sinh_n100:
      SA + LBS: độ rộng chùm k ; EHO: hệ số alpha.

Cách chạy:  python thuc_nghiem.py
"""

import csv
import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")   # vẽ hình ra file, không cần mở cửa sổ
import matplotlib.pyplot as plt

from bai_toan import tong_trong_luong
from du_lieu import doc_du_lieu, THU_MUC_DU_LIEU
from sa_lbs import sa_lbs
from eho import eho

THU_MUC_KET_QUA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ket_qua")
SO_LAN_CHAY = 30
CAC_BO_DU_LIEU = ["P01", "P05", "P07", "P08", "Sinh_n20", "Sinh_n50", "Sinh_n100"]
BO_VE_HOI_TU = ["P08", "Sinh_n50", "Sinh_n100"]

# Tham số mặc định (dùng chung cho thực nghiệm chính và giao diện)
THAM_SO_SA_LBS = {"k": 5, "so_lang_gieng": 4, "T0": None, "ti_le_T_cuoi": 0.001}
THAM_SO_EHO = {"so_thi_toc": 5, "so_voi_moi_toc": 10, "alpha": 0.5, "beta": 0.1,
               "can_duoi": -4.0, "can_tren": 4.0}


def ngan_sach_cho(bai_toan):
    """Ngân sách đánh giá dùng chung cho cả hai thuật toán."""
    return 200 * bai_toan.n


def chay_mot_lan(ten_thuat_toan, bai_toan, ngan_sach, seed, tham_so):
    """Chạy 1 lần một thuật toán, trả về (HamMucTieu, thời gian chạy giây)."""
    bat_dau = time.perf_counter()
    if ten_thuat_toan == "SA+LBS":
        ham = sa_lbs(bai_toan, ngan_sach=ngan_sach, seed=seed, **tham_so)
    else:
        ham = eho(bai_toan, ngan_sach=ngan_sach, seed=seed, **tham_so)
    thoi_gian = time.perf_counter() - bat_dau
    return ham, thoi_gian


def chay_nhieu_lan(ten_thuat_toan, bai_toan, tham_so, so_lan=SO_LAN_CHAY):
    """Chạy nhiều lần, trả về danh sách kết quả từng lần và ma trận lịch sử hội tụ."""
    ngan_sach = ngan_sach_cho(bai_toan)
    ket_qua = []
    lich_su = []
    for seed in range(1, so_lan + 1):
        ham, tg = chay_mot_lan(ten_thuat_toan, bai_toan, ngan_sach, seed, tham_so)
        x = ham.loi_giai_tot_nhat
        ket_qua.append({
            "bo_du_lieu": bai_toan.ten,
            "thuat_toan": ten_thuat_toan,
            "lan_chay": seed,
            "seed": seed,
            "ngan_sach": ngan_sach,
            "gia_tri": ham.gia_tri_tot_nhat,
            "trong_luong": tong_trong_luong(x, bai_toan),
            "suc_chua": bai_toan.suc_chua,
            "toi_uu": bai_toan.toi_uu,
            "dat_toi_uu": int(ham.gia_tri_tot_nhat == bai_toan.toi_uu),
            "thoi_gian_s": round(tg, 4),
            "mon_duoc_chon": " ".join(str(i + 1) for i in range(bai_toan.n) if x[i] == 1),
        })
        lich_su.append(ham.lich_su)
    return ket_qua, np.array(lich_su, dtype=float)


def thong_ke(ket_qua, toi_uu):
    """Tính các chỉ số thống kê từ danh sách kết quả của 30 lần chạy."""
    gia_tri = np.array([r["gia_tri"] for r in ket_qua], dtype=float)
    thoi_gian = np.array([r["thoi_gian_s"] for r in ket_qua], dtype=float)
    tb = gia_tri.mean()
    return {
        "tot_nhat": int(gia_tri.max()),
        "trung_binh": round(float(tb), 2),
        "te_nhat": int(gia_tri.min()),
        "do_lech_chuan": round(float(gia_tri.std(ddof=1)), 2),
        "sai_lech_tb_phan_tram": round(float((toi_uu - tb) / toi_uu * 100), 3),
        "sai_lech_te_nhat_phan_tram": round(float((toi_uu - gia_tri.min()) / toi_uu * 100), 3),
        "so_lan_dat_toi_uu": int(sum(r["dat_toi_uu"] for r in ket_qua)),
        "thoi_gian_tb_s": round(float(thoi_gian.mean()), 4),
    }


def ghi_csv(duong_dan, cac_dong):
    """Ghi danh sách dict ra file CSV (UTF-8 có BOM để Excel đọc đúng tiếng Việt)."""
    with open(duong_dan, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(cac_dong[0].keys()))
        w.writeheader()
        w.writerows(cac_dong)


def ve_hoi_tu(ten_bo, toi_uu, lich_su_theo_tt):
    """Vẽ đường hội tụ trung bình (30 lần) của hai thuật toán và lưu CSV + PNG."""
    plt.figure(figsize=(7, 4.2))
    dong_csv = []
    so_diem = lich_su_theo_tt["SA+LBS"].shape[1]
    buoc = max(1, so_diem // 100)
    chi_so = list(range(0, so_diem, buoc))
    if chi_so[-1] != so_diem - 1:
        chi_so.append(so_diem - 1)
    for tt, mau in [("SA+LBS", "tab:blue"), ("EHO", "tab:orange")]:
        tb = lich_su_theo_tt[tt].mean(axis=0)
        plt.plot(np.arange(1, so_diem + 1), tb, label=tt, color=mau)
        for i in chi_so:
            dong_csv.append({"thuat_toan": tt, "so_lan_danh_gia": i + 1,
                             "gia_tri_tot_nhat_trung_binh": round(tb[i], 2)})
    plt.axhline(toi_uu, color="gray", linestyle="--", label="Tối ưu = %d" % toi_uu)
    plt.xlabel("Số lần đánh giá hàm mục tiêu")
    plt.ylabel("Giá trị tốt nhất (trung bình 30 lần)")
    plt.title("Hội tụ trên bộ " + ten_bo)
    # Phóng to vùng gần tối ưu để dễ nhìn
    gia_tri_dau = min(lich_su_theo_tt["SA+LBS"].mean(axis=0)[so_diem // 20],
                      lich_su_theo_tt["EHO"].mean(axis=0)[so_diem // 20])
    plt.ylim(gia_tri_dau, toi_uu + (toi_uu - gia_tri_dau) * 0.05)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(THU_MUC_KET_QUA, "hoi_tu_%s.png" % ten_bo), dpi=150)
    plt.close()
    ghi_csv(os.path.join(THU_MUC_KET_QUA, "hoi_tu_%s.csv" % ten_bo), dong_csv)


def ve_hop(cac_dong_chi_tiet):
    """Vẽ biểu đồ hộp sai lệch (%) so với tối ưu của 30 lần chạy trên mỗi bộ."""
    fig, ax = plt.subplots(figsize=(9, 4.2))
    vi_tri = []
    du_lieu = []
    nhan = []
    for i, ten in enumerate(CAC_BO_DU_LIEU):
        for j, tt in enumerate(["SA+LBS", "EHO"]):
            gt = [(r["toi_uu"] - r["gia_tri"]) / r["toi_uu"] * 100
                  for r in cac_dong_chi_tiet if r["bo_du_lieu"] == ten and r["thuat_toan"] == tt]
            du_lieu.append(gt)
            vi_tri.append(i * 3 + j)
        nhan.append(ten)
    hop = ax.boxplot(du_lieu, positions=vi_tri, widths=0.8, patch_artist=True)
    for k, h in enumerate(hop["boxes"]):
        h.set_facecolor("tab:blue" if k % 2 == 0 else "tab:orange")
        h.set_alpha(0.6)
    ax.set_xticks([i * 3 + 0.5 for i in range(len(CAC_BO_DU_LIEU))])
    ax.set_xticklabels(nhan)
    ax.set_ylabel("Sai lệch so với tối ưu (%)")
    ax.set_title("Phân bố sai lệch của 30 lần chạy (xanh: SA+LBS, cam: EHO)")
    ax.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(THU_MUC_KET_QUA, "phan_bo_sai_lech.png"), dpi=150)
    plt.close()


def thu_tham_so(ten_thuat_toan, ten_tham_so, cac_gia_tri, tham_so_goc, bai_toan):
    """Chạy lại 30 lần với vài giá trị của MỘT tham số, giữ nguyên các tham số khác."""
    cac_dong = []
    duong = {}
    for gt in cac_gia_tri:
        ts = dict(tham_so_goc)
        ts[ten_tham_so] = gt
        kq, ls = chay_nhieu_lan(ten_thuat_toan, bai_toan, ts)
        dong = {"thuat_toan": ten_thuat_toan, "bo_du_lieu": bai_toan.ten,
                "tham_so": ten_tham_so, "gia_tri_tham_so": gt}
        dong.update(thong_ke(kq, bai_toan.toi_uu))
        cac_dong.append(dong)
        duong[gt] = ls.mean(axis=0)
        print("  ", ten_thuat_toan, ten_tham_so, "=", gt, "->", dong["trung_binh"])
    # Vẽ đường hội tụ cho từng giá trị tham số
    plt.figure(figsize=(7, 4.2))
    so_diem = len(next(iter(duong.values())))
    for gt, tb in duong.items():
        plt.plot(np.arange(1, so_diem + 1), tb, label="%s = %s" % (ten_tham_so, gt))
    plt.axhline(bai_toan.toi_uu, color="gray", linestyle="--", label="Tối ưu")
    y0 = min(tb[so_diem // 20] for tb in duong.values())
    plt.ylim(y0, bai_toan.toi_uu + (bai_toan.toi_uu - y0) * 0.05)
    plt.xlabel("Số lần đánh giá hàm mục tiêu")
    plt.ylabel("Giá trị tốt nhất (trung bình 30 lần)")
    plt.title("%s: thay đổi %s trên bộ %s" % (ten_thuat_toan, ten_tham_so, bai_toan.ten))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    ten_file = "thu_tham_so_%s" % ("sa_lbs" if ten_thuat_toan == "SA+LBS" else "eho")
    plt.savefig(os.path.join(THU_MUC_KET_QUA, ten_file + ".png"), dpi=150)
    plt.close()
    ghi_csv(os.path.join(THU_MUC_KET_QUA, ten_file + ".csv"), cac_dong)


def main():
    os.makedirs(THU_MUC_KET_QUA, exist_ok=True)
    tat_ca_chi_tiet = []
    tat_ca_thong_ke = []

    # 1. Thực nghiệm chính
    for ten in CAC_BO_DU_LIEU:
        bt = doc_du_lieu(os.path.join(THU_MUC_DU_LIEU, ten + ".json"))
        print("Bộ", ten, "- n =", bt.n, "- ngân sách =", ngan_sach_cho(bt))
        lich_su_theo_tt = {}
        for tt, ts in [("SA+LBS", THAM_SO_SA_LBS), ("EHO", THAM_SO_EHO)]:
            kq, ls = chay_nhieu_lan(tt, bt, ts)
            tat_ca_chi_tiet.extend(kq)
            dong = {"bo_du_lieu": ten, "n": bt.n, "suc_chua": bt.suc_chua,
                    "toi_uu": bt.toi_uu, "ngan_sach": ngan_sach_cho(bt), "thuat_toan": tt}
            dong.update(thong_ke(kq, bt.toi_uu))
            tat_ca_thong_ke.append(dong)
            lich_su_theo_tt[tt] = ls
            print("  ", tt, dong)
        if ten in BO_VE_HOI_TU:
            ve_hoi_tu(ten, bt.toi_uu, lich_su_theo_tt)

    ghi_csv(os.path.join(THU_MUC_KET_QUA, "chi_tiet_cac_lan_chay.csv"), tat_ca_chi_tiet)
    ghi_csv(os.path.join(THU_MUC_KET_QUA, "thong_ke.csv"), tat_ca_thong_ke)
    ve_hop(tat_ca_chi_tiet)

    # 2. Thử thêm 1 tham số cho mỗi thuật toán trên bộ Sinh_n100
    bt = doc_du_lieu(os.path.join(THU_MUC_DU_LIEU, "Sinh_n100.json"))
    print("Thử tham số trên", bt.ten)
    thu_tham_so("SA+LBS", "k", [1, 5, 10], THAM_SO_SA_LBS, bt)
    thu_tham_so("EHO", "alpha", [0.25, 0.5, 1.0], THAM_SO_EHO, bt)
    print("Xong. Kết quả nằm trong thư mục ket_qua/")


if __name__ == "__main__":
    main()
