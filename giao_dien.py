# -*- coding: utf-8 -*-
"""
giao_dien.py
Giao diện dạng form (Tkinter) để chạy thử SA + LBS và EHO trên bài toán cái túi.

Cách chạy:  python giao_dien.py
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from bai_toan import BaiToanCaiTui, tong_trong_luong
from du_lieu import (doc_du_lieu, danh_sach_bo_du_lieu, sinh_du_lieu, quy_hoach_dong,
                     co_the_dung_quy_hoach_dong, THU_MUC_DU_LIEU)
from thuc_nghiem import chay_mot_lan, THAM_SO_SA_LBS, THAM_SO_EHO


class UngDung:
    def __init__(self, root):
        self.root = root
        self.root.title("Đề tài 9 - SA kết hợp Local Beam Search và EHO cho bài toán cái túi")
        self.root.geometry("1200x770")
        self.root.minsize(1000, 760)
        self.bai_toan = None

        khung_trai = ttk.Frame(root, padding=8)
        khung_trai.pack(side="left", fill="y")
        khung_phai = ttk.Frame(root, padding=8)
        khung_phai.pack(side="left", fill="both", expand=True)

        self.tao_khung_du_lieu(khung_trai)
        self.tao_khung_thuat_toan(khung_trai)
        self.tao_khung_tham_so(khung_trai)
        ttk.Button(khung_trai, text="CHẠY", command=self.chay).pack(fill="x", pady=8, ipady=4)

        self.tao_khung_ket_qua(khung_phai)

        # Nạp bộ dữ liệu đầu tiên
        if self.cb_du_lieu["values"]:
            self.cb_du_lieu.current(0)
            self.chon_bo_co_san()

    # ------------------------------------------------------------------
    # Phần 1: dữ liệu
    # ------------------------------------------------------------------
    def tao_khung_du_lieu(self, cha):
        khung = ttk.LabelFrame(cha, text="1. Dữ liệu", padding=6)
        khung.pack(fill="x", pady=4)

        ttk.Label(khung, text="Bộ có sẵn:").grid(row=0, column=0, sticky="w")
        self.cb_du_lieu = ttk.Combobox(khung, state="readonly", width=22,
                                       values=[f[:-5] for f in danh_sach_bo_du_lieu()])
        self.cb_du_lieu.grid(row=0, column=1, columnspan=3, sticky="we", pady=2)
        self.cb_du_lieu.bind("<<ComboboxSelected>>", lambda e: self.chon_bo_co_san())

        ttk.Label(khung, text="Sinh bộ mới: n =").grid(row=1, column=0, sticky="w")
        self.o_n = ttk.Entry(khung, width=6)
        self.o_n.insert(0, "30")
        self.o_n.grid(row=1, column=1, sticky="w")
        ttk.Label(khung, text="seed =").grid(row=1, column=2, sticky="e")
        self.o_seed_sinh = ttk.Entry(khung, width=6)
        self.o_seed_sinh.insert(0, "7")
        self.o_seed_sinh.grid(row=1, column=3, sticky="w")
        ttk.Button(khung, text="Sinh bộ mới", command=self.sinh_bo_moi).grid(
            row=2, column=0, columnspan=4, sticky="we", pady=2)
        ttk.Button(khung, text="Mở file JSON...", command=self.mo_file).grid(
            row=3, column=0, columnspan=2, sticky="we", pady=2)
        ttk.Button(khung, text="Nhập tay...", command=self.nhap_tay).grid(
            row=3, column=2, columnspan=2, sticky="we", pady=2)

        self.nhan_thong_tin = ttk.Label(khung, text="", foreground="navy", wraplength=280)
        self.nhan_thong_tin.grid(row=4, column=0, columnspan=4, sticky="w", pady=4)

    def dat_bai_toan(self, bt):
        """Ghi nhận bài toán đang dùng và tính tối ưu bằng DP nếu chưa biết."""
        if bt.toi_uu is None and co_the_dung_quy_hoach_dong(bt):
            bt.toi_uu = quy_hoach_dong(bt)[0]
        self.bai_toan = bt
        toi_uu = bt.toi_uu if bt.toi_uu is not None else "chưa biết"
        self.nhan_thong_tin.config(
            text="Đang dùng: %s\nSố món n = %d, sức chứa C = %d\nTối ưu đã biết: %s\n"
                 "Ngân sách gợi ý (200 x n): %d" % (bt.ten, bt.n, bt.suc_chua, toi_uu, 200 * bt.n))
        self.o_ngan_sach.delete(0, "end")
        self.o_ngan_sach.insert(0, str(200 * bt.n))

    def chon_bo_co_san(self):
        ten = self.cb_du_lieu.get()
        self.dat_bai_toan(doc_du_lieu(os.path.join(THU_MUC_DU_LIEU, ten + ".json")))

    def sinh_bo_moi(self):
        try:
            n = int(self.o_n.get())
            seed = int(self.o_seed_sinh.get())
            if n < 2 or n > 500:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi", "n phải là số nguyên từ 2 đến 500, seed là số nguyên.")
            return
        self.dat_bai_toan(sinh_du_lieu(n, seed))

    def mo_file(self):
        duong_dan = filedialog.askopenfilename(filetypes=[("JSON", "*.json")],
                                               initialdir=THU_MUC_DU_LIEU)
        if duong_dan:
            try:
                self.dat_bai_toan(doc_du_lieu(duong_dan))
            except Exception as loi:
                messagebox.showerror("Lỗi", "Không đọc được file: %s" % loi)

    def nhap_tay(self):
        """Mở cửa sổ nhỏ để gõ trọng lượng, giá trị và sức chứa."""
        cua_so = tk.Toplevel(self.root)
        cua_so.title("Nhập dữ liệu")
        ttk.Label(cua_so, text="Trọng lượng (cách nhau bởi dấu phẩy):").pack(anchor="w", padx=6)
        o_w = ttk.Entry(cua_so, width=60)
        o_w.pack(padx=6)
        ttk.Label(cua_so, text="Giá trị (cách nhau bởi dấu phẩy):").pack(anchor="w", padx=6)
        o_v = ttk.Entry(cua_so, width=60)
        o_v.pack(padx=6)
        ttk.Label(cua_so, text="Sức chứa:").pack(anchor="w", padx=6)
        o_c = ttk.Entry(cua_so, width=20)
        o_c.pack(anchor="w", padx=6)

        def dong_y():
            try:
                w = [int(s) for s in o_w.get().split(",")]
                v = [int(s) for s in o_v.get().split(",")]
                c = int(o_c.get())
                if len(w) != len(v) or len(w) < 2 or min(w) <= 0 or min(v) <= 0 or c <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Lỗi", "Dữ liệu không hợp lệ: hai danh sách phải cùng độ dài, "
                                            "các số là số nguyên dương.", parent=cua_so)
                return
            self.dat_bai_toan(BaiToanCaiTui("Nhap_tay", w, v, c))
            cua_so.destroy()

        ttk.Button(cua_so, text="Đồng ý", command=dong_y).pack(pady=6)

    # ------------------------------------------------------------------
    # Phần 2 và 3: thuật toán, tham số
    # ------------------------------------------------------------------
    def tao_khung_thuat_toan(self, cha):
        khung = ttk.LabelFrame(cha, text="2. Thuật toán", padding=6)
        khung.pack(fill="x", pady=4)
        self.lua_chon = tk.StringVar(value="Cả hai")
        for nhan in ["SA+LBS", "EHO", "Cả hai"]:
            ttk.Radiobutton(khung, text=nhan if nhan != "Cả hai" else "Chạy cả hai để so sánh",
                            value=nhan, variable=self.lua_chon).pack(anchor="w")

    def them_o(self, khung, hang, nhan, gia_tri):
        ttk.Label(khung, text=nhan).grid(row=hang, column=0, sticky="w")
        o = ttk.Entry(khung, width=10)
        o.insert(0, gia_tri)
        o.grid(row=hang, column=1, sticky="w", pady=1)
        return o

    def tao_khung_tham_so(self, cha):
        khung = ttk.LabelFrame(cha, text="3. Tham số", padding=6)
        khung.pack(fill="x", pady=4)
        self.o_ngan_sach = self.them_o(khung, 0, "Ngân sách (số lần đánh giá)", "2000")
        self.o_seed = self.them_o(khung, 1, "Seed (để trống = ngẫu nhiên)", "1")

        ttk.Label(khung, text="SA + LBS", font=("", 9, "bold")).grid(row=2, column=0, sticky="w", pady=(6, 0))
        self.o_k = self.them_o(khung, 3, "Độ rộng chùm k", str(THAM_SO_SA_LBS["k"]))
        self.o_m = self.them_o(khung, 4, "Số láng giềng mỗi trạng thái m", str(THAM_SO_SA_LBS["so_lang_gieng"]))
        self.o_T0 = self.them_o(khung, 5, "T0 (trống = tự động)", "")
        self.o_T_cuoi = self.them_o(khung, 6, "Tỉ lệ T cuối / T0", str(THAM_SO_SA_LBS["ti_le_T_cuoi"]))

        ttk.Label(khung, text="EHO", font=("", 9, "bold")).grid(row=7, column=0, sticky="w", pady=(6, 0))
        self.o_so_toc = self.them_o(khung, 8, "Số thị tộc", str(THAM_SO_EHO["so_thi_toc"]))
        self.o_so_voi = self.them_o(khung, 9, "Số voi mỗi thị tộc", str(THAM_SO_EHO["so_voi_moi_toc"]))
        self.o_alpha = self.them_o(khung, 10, "alpha", str(THAM_SO_EHO["alpha"]))
        self.o_beta = self.them_o(khung, 11, "beta", str(THAM_SO_EHO["beta"]))

    def doc_tham_so(self):
        """Đọc tham số từ form, báo lỗi nếu nhập sai."""
        ngan_sach = int(self.o_ngan_sach.get())
        seed = int(self.o_seed.get()) if self.o_seed.get().strip() else None
        ts_sa = {
            "k": int(self.o_k.get()),
            "so_lang_gieng": int(self.o_m.get()),
            "T0": float(self.o_T0.get()) if self.o_T0.get().strip() else None,
            "ti_le_T_cuoi": float(self.o_T_cuoi.get()),
        }
        ts_eho = {
            "so_thi_toc": int(self.o_so_toc.get()),
            "so_voi_moi_toc": int(self.o_so_voi.get()),
            "alpha": float(self.o_alpha.get()),
            "beta": float(self.o_beta.get()),
            "can_duoi": THAM_SO_EHO["can_duoi"],
            "can_tren": THAM_SO_EHO["can_tren"],
        }
        if ngan_sach < 10 or ts_sa["k"] < 1 or ts_sa["so_lang_gieng"] < 1 \
                or ts_eho["so_thi_toc"] < 1 or ts_eho["so_voi_moi_toc"] < 2 \
                or not (0 < ts_sa["ti_le_T_cuoi"] < 1) or (ts_sa["T0"] is not None and ts_sa["T0"] <= 0):
            raise ValueError
        return ngan_sach, seed, ts_sa, ts_eho

    # ------------------------------------------------------------------
    # Phần kết quả
    # ------------------------------------------------------------------
    def tao_khung_ket_qua(self, cha):
        khung = ttk.LabelFrame(cha, text="Kết quả", padding=6)
        khung.pack(fill="both", expand=True)

        cot = ("tt", "gia_tri", "trong_luong", "sai_lech", "thoi_gian", "so_mon")
        tieu_de = ("Thuật toán", "Tổng giá trị", "Tổng trọng lượng", "Sai lệch (%)",
                   "Thời gian (s)", "Số món chọn")
        self.bang = ttk.Treeview(khung, columns=cot, show="headings", height=3)
        for c, t in zip(cot, tieu_de):
            self.bang.heading(c, text=t)
            self.bang.column(c, width=120, anchor="center")
        self.bang.pack(fill="x")

        ttk.Label(khung, text="Món được chọn (đánh số từ 1):").pack(anchor="w", pady=(6, 0))
        self.o_mon = tk.Text(khung, height=4, wrap="word")
        self.o_mon.pack(fill="x")

        self.hinh = Figure(figsize=(7, 3.6), dpi=100)
        self.truc = self.hinh.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.hinh, master=khung)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)

    def chay(self):
        if self.bai_toan is None:
            messagebox.showwarning("Chú ý", "Hãy chọn hoặc tạo một bộ dữ liệu trước.")
            return
        try:
            ngan_sach, seed, ts_sa, ts_eho = self.doc_tham_so()
        except ValueError:
            messagebox.showerror("Lỗi", "Tham số không hợp lệ. Vui lòng kiểm tra lại các ô nhập.")
            return

        lua_chon = self.lua_chon.get()
        danh_sach = ["SA+LBS", "EHO"] if lua_chon == "Cả hai" else [lua_chon]

        self.root.config(cursor="watch")
        self.root.update()
        bt = self.bai_toan
        for dong in self.bang.get_children():
            self.bang.delete(dong)
        self.o_mon.delete("1.0", "end")
        self.truc.clear()

        for tt in danh_sach:
            ts = ts_sa if tt == "SA+LBS" else ts_eho
            ham, thoi_gian = chay_mot_lan(tt, bt, ngan_sach, seed, ts)
            x = ham.loi_giai_tot_nhat
            mon = [i + 1 for i in range(bt.n) if x[i] == 1]
            if bt.toi_uu:
                sai_lech = "%.3f" % ((bt.toi_uu - ham.gia_tri_tot_nhat) / bt.toi_uu * 100)
            else:
                sai_lech = "không rõ tối ưu"
            self.bang.insert("", "end", values=(
                tt, ham.gia_tri_tot_nhat, "%d / %d" % (tong_trong_luong(x, bt), bt.suc_chua),
                sai_lech, "%.3f" % thoi_gian, len(mon)))
            self.o_mon.insert("end", "%s: %s\n" % (tt, ", ".join(str(i) for i in mon)))
            self.truc.plot(range(1, len(ham.lich_su) + 1), ham.lich_su, label=tt)

        if bt.toi_uu:
            self.truc.axhline(bt.toi_uu, color="gray", linestyle="--", label="Tối ưu")
        self.truc.set_xlabel("Số lần đánh giá hàm mục tiêu")
        self.truc.set_ylabel("Giá trị tốt nhất")
        self.truc.set_title("Biểu đồ hội tụ - " + bt.ten)
        self.truc.legend()
        self.truc.grid(alpha=0.3)
        self.hinh.tight_layout()
        self.canvas.draw()
        self.root.config(cursor="")


if __name__ == "__main__":
    root = tk.Tk()
    UngDung(root)
    root.mainloop()
