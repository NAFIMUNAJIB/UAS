import customtkinter as ctk
from tkinter import ttk, messagebox
from barang import ambil_semua_barang, tambah_barang_gui, ambil_stok_menipis
from transaksi import catat_transaksi_gui, ambil_riwayat_transaksi

C = {
    "bg":            "#FFF9F5",   # background utama (krem)
    "sidebar_bg":    "#5E1322",   # sidebar marun tua
    "sidebar_hover": "#722033",   # hover menu
    "sidebar_active":"#8A2A3F",   # menu aktif
    "sidebar_line":  "#7A2335",   # garis pemisah di sidebar
    "sidebar_card":  "#6E1D2E",   # kartu profil
    "sidebar_text":  "#E6BCC3",   # teks menu non-aktif
    "sidebar_muted": "#C48A94",   # label kecil sidebar
    "card_bg":       "#FFFFFF",
    "card_soft":     "#F7E9E7",
    "header_bg":     "#FFFFFF",
    "accent_purple": "#861F31",   # warna utama (maroon)
    "accent_hover":  "#6E1828",
    "accent_blue":   "#2563EB",
    "accent_green":  "#059669",
    "accent_orange": "#D97706",
    "accent_red":    "#DC2626",
    "text_primary":  "#211719",
    "text_muted":    "#74676A",
    "text_light":    "#9E9092",
    "border":        "#E7DCDD",
    "input_bg":      "#FFFFFF",
    "input_border":  "#DED5D5",
    "tree_bg":       "#FFFFFF",
    "tree_even":     "#FDF6F3",
    "tree_sel":      "#F7E1E4",
    "tree_head_bg":  "#F7E9E7",
    "tree_head_fg":  "#861F31",
    # warna ikon
    "tint_maroon":   "#F9E3E6",
    "tint_blue":     "#E3ECFD",
    "tint_red":      "#FDECEC",
    "tint_green":    "#DDF3EA",
    # aksi transaksi
    "ok":            "#2F855A",
    "ok_hover":      "#276F4A",
    "warn":          "#EFB62F",
    "warn_hover":    "#DBA11E",
    "warn_text":     "#3B2604",   
}

FONT = "Segoe UI"


def _fokus(entry):
    """Border input berubah marun saat dipilih."""
    entry.bind("<FocusIn>",
               lambda e: entry.configure(border_color=C["accent_purple"], border_width=2),
               add="+")
    entry.bind("<FocusOut>",
               lambda e: entry.configure(border_color=C["input_border"], border_width=1),
               add="+")


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, user_data: dict, on_logout):
        super().__init__(master, corner_radius=0, fg_color=C["bg"])
        self.user_data   = user_data
        self.on_logout   = on_logout
        self._nav_btns   = []

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._buat_sidebar()

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=C["bg"])
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        self._tampilkan_dashboard()
        self.after(400, self._cek_alert)

    # ══════════════════════════════════════════════════════════════════════════
    # SIDEBAR
    # ══════════════════════════════════════════════════════════════════════════
    def _buat_sidebar(self):
        sb = ctk.CTkFrame(self, width=260, corner_radius=0,
                          fg_color=C["sidebar_bg"])
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_rowconfigure(5, weight=1)
        sb.grid_propagate(False)
        self.sidebar = sb

        # Brand
        brand_f = ctk.CTkFrame(sb, fg_color="transparent")
        brand_f.grid(row=0, column=0, padx=20, pady=(26, 18), sticky="w")

        logo_box = ctk.CTkFrame(brand_f, width=42, height=42, corner_radius=12,
                                fg_color="white")
        logo_box.pack(side="left", padx=(0, 12))
        logo_box.pack_propagate(False)
        ctk.CTkLabel(logo_box, text="📦", font=ctk.CTkFont(size=20)).place(
            relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(brand_f, text="Stock Manager\nPRO",
                     font=ctk.CTkFont(family=FONT, size=15, weight="bold"),
                     text_color="white", justify="left").pack(side="left")

        # Divider
        ctk.CTkFrame(sb, height=1, fg_color=C["sidebar_line"]).grid(
            row=1, column=0, sticky="ew", padx=18, pady=(0, 16))

        # Profil
        prof_f = ctk.CTkFrame(sb, corner_radius=16, fg_color=C["sidebar_card"],
                              border_width=1, border_color=C["sidebar_line"])
        prof_f.grid(row=2, column=0, padx=16, pady=(0, 22), sticky="ew")

        avatar = ctk.CTkFrame(prof_f, width=40, height=40, corner_radius=20,
                              fg_color="white")
        avatar.pack(side="left", padx=(14, 10), pady=14)
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text="👤", font=ctk.CTkFont(size=17)).place(
            relx=0.5, rely=0.5, anchor="center")

        info_f = ctk.CTkFrame(prof_f, fg_color="transparent")
        info_f.pack(side="left", pady=14)
        ctk.CTkLabel(info_f, text=self.user_data['nama_lengkap'],
                     font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
                     text_color="white").pack(anchor="w")
        ctk.CTkLabel(info_f, text=self.user_data['peran'].upper(),
                     font=ctk.CTkFont(family=FONT, size=10, weight="bold"),
                     text_color="#F2B8B5").pack(anchor="w")

        # Navigasi
        nav_lbl = ctk.CTkLabel(sb, text="MENU UTAMA",
                               font=ctk.CTkFont(family=FONT, size=10, weight="bold"),
                               text_color=C["sidebar_muted"])
        nav_lbl.grid(row=3, column=0, sticky="w", padx=24, pady=(0, 8))

        nav_f = ctk.CTkFrame(sb, fg_color="transparent")
        nav_f.grid(row=4, column=0, sticky="ew", padx=14)

        nav_items = [
            ("📊", "Dashboard & Stok",   self._tampilkan_dashboard),
            ("➕", "Tambah Barang",       self._tampilkan_tambah_barang),
            ("🔄", "Transaksi Stok",      self._tampilkan_transaksi),
            ("📜", "Riwayat Transaksi",   self._tampilkan_riwayat),
        ]
        for icon, label, cmd in nav_items:
            btn = self._nav_btn(nav_f, icon, label, cmd)
            self._nav_btns.append(btn)

        self._set_active(self._nav_btns[0])

        # Logout
        ctk.CTkButton(
            sb, text="🚪  Keluar (Logout)", height=44, corner_radius=12,
            fg_color="transparent", hover_color=C["sidebar_hover"],
            border_width=1, border_color="#A8404F",
            text_color="#FFD9DE",
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            command=self._konfirmasi_logout
        ).grid(row=7, column=0, padx=16, pady=(4, 22), sticky="ew")

    def _nav_btn(self, parent, icon, label, cmd):
        btn = ctk.CTkButton(
            parent, text=f"  {icon}  {label}", height=46, corner_radius=12,
            anchor="w", font=ctk.CTkFont(family=FONT, size=13),
            fg_color="transparent",
            text_color=C["sidebar_text"],
            hover_color=C["sidebar_hover"],
            command=lambda b=None, c=cmd: (self._set_active(btn), c())
        )
        btn.pack(fill="x", pady=3)
        return btn

    def _set_active(self, active_btn):
        for b in self._nav_btns:
            b.configure(fg_color="transparent", text_color=C["sidebar_text"],
                        font=ctk.CTkFont(family=FONT, size=13))
        active_btn.configure(fg_color=C["sidebar_active"], text_color="white",
                             font=ctk.CTkFont(family=FONT, size=13, weight="bold"))

    # ══════════════════════════════════════════════════════════════════════════
    # PAGE HEADER
    # ══════════════════════════════════════════════════════════════════════════
    def _page_header(self, judul, subjudul=""):
        header = ctk.CTkFrame(self.main_frame, fg_color=C["header_bg"],
                              corner_radius=0, height=76,
                              border_width=1, border_color=C["border"])
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)

        ctk.CTkFrame(header, width=5, height=34, corner_radius=3,
                     fg_color=C["accent_purple"]).grid(
            row=0, column=0, padx=(28, 0), pady=21, sticky="w")

        txt_f = ctk.CTkFrame(header, fg_color="transparent")
        txt_f.grid(row=0, column=1, padx=(14, 28), pady=12, sticky="w")

        ctk.CTkLabel(txt_f, text=judul,
                     font=ctk.CTkFont(family=FONT, size=20, weight="bold"),
                     text_color=C["text_primary"]).pack(anchor="w")
        if subjudul:
            ctk.CTkLabel(txt_f, text=subjudul,
                         font=ctk.CTkFont(family=FONT, size=12),
                         text_color=C["text_muted"]).pack(anchor="w")

    # ══════════════════════════════════════════════════════════════════════════
    # HELPERS
    # ══════════════════════════════════════════════════════════════════════════
    def _bersihkan(self):
        for w in self.main_frame.winfo_children():
            w.destroy()

    def _cek_alert(self):
        menipis = ambil_stok_menipis()
        if menipis:
            daftar = "\n".join(
                [f"• {b['nama_barang']}  (Sisa: {b['stok']}, Min: {b['stok_minimum']})"
                 for b in menipis])
            messagebox.showwarning("⚠️ Stok Menipis!", f"Barang berikut hampir habis:\n\n{daftar}")

    def _konfirmasi_logout(self):
        if messagebox.askyesno("Konfirmasi Logout", "Yakin ingin keluar dari sesi ini?"):
            self.on_logout()

    def _style_tree(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Pro.Treeview",
                    background=C["tree_bg"],
                    foreground=C["text_primary"],
                    rowheight=38,
                    fieldbackground=C["tree_bg"],
                    borderwidth=0,
                    font=(FONT, 10))
        s.configure("Pro.Treeview.Heading",
                    background=C["tree_head_bg"],
                    foreground=C["tree_head_fg"],
                    relief="flat",
                    padding=(6, 9),
                    font=(FONT, 10, "bold"))
        s.map("Pro.Treeview",
              background=[("selected", C["tree_sel"])],
              foreground=[("selected", C["accent_purple"])])
        s.map("Pro.Treeview.Heading",
              background=[("active", "#F1DAD8")])

    # ══════════════════════════════════════════════════════════════════════════
    # DASHBOARD UTAMA
    # ══════════════════════════════════════════════════════════════════════════
    def _tampilkan_dashboard(self):
        self._bersihkan()
        self._page_header("Dashboard & Stok",
                          "Pantau inventaris dan kondisi stok barang terkini")

        body = ctk.CTkScrollableFrame(self.main_frame, fg_color=C["bg"],
                                      scrollbar_button_color=C["border"],
                                      scrollbar_button_hover_color=C["accent_purple"])
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)

        # ── Kartu Statistik ──────────────────────────────────────────────
        data_barang  = ambil_semua_barang()
        data_menipis = ambil_stok_menipis()
        total_item   = len(data_barang)
        total_stok   = sum(b['stok'] for b in data_barang)

        stat_f = ctk.CTkFrame(body, fg_color="transparent")
        stat_f.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 20))
        stat_f.grid_columnconfigure((0, 1, 2), weight=1, uniform="stat")

        stat_data = [
            ("📦", "Total Jenis Barang",   str(total_item),         "item",
             C["accent_purple"], C["tint_maroon"]),
            ("🏭", "Total Unit di Gudang", str(total_stok),         "unit",
             C["accent_blue"],   C["tint_blue"]),
            ("⚠️", "Stok Menipis",         str(len(data_menipis)), "item",
             C["accent_red"] if data_menipis else C["accent_green"],
             C["tint_red"] if data_menipis else C["tint_green"]),
        ]
        for col, (icon, judul, nilai, satuan, clr, bg) in enumerate(stat_data):
            self._kartu_stat(stat_f, col, icon, judul, nilai, satuan, clr, bg)

        # ── Tabel Inventaris ─────────────────────────────────────────────
        tbl_card = ctk.CTkFrame(body, corner_radius=20, fg_color=C["card_bg"],
                                border_width=1, border_color=C["border"])
        tbl_card.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 24))
        tbl_card.grid_columnconfigure(0, weight=1)
        tbl_card.grid_rowconfigure(1, weight=1)

        th_f = ctk.CTkFrame(tbl_card, fg_color="transparent")
        th_f.grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 0))
        ctk.CTkLabel(th_f, text="Daftar Inventaris & Stok Barang",
                     font=ctk.CTkFont(family=FONT, size=16, weight="bold"),
                     text_color=C["text_primary"]).pack(side="left")

        badge = ctk.CTkFrame(th_f, corner_radius=20, fg_color=C["tint_maroon"])
        badge.pack(side="left", padx=12)
        ctk.CTkLabel(badge, text=f"  {total_item} produk  ",
                     font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                     text_color=C["accent_purple"]).pack(padx=4, pady=3)

        self._style_tree()
        kolom = ("id", "kode", "nama", "kategori", "supplier", "stok", "min", "harga")
        tree = ttk.Treeview(tbl_card, columns=kolom, show="headings",
                            style="Pro.Treeview")

        headings = [
            ("id",       "ID",          45),
            ("kode",     "Kode",        95),
            ("nama",     "Nama Barang", 210),
            ("kategori", "Kategori",    140),
            ("supplier", "Supplier",    140),
            ("stok",     "Stok",        70),
            ("min",      "Min Stok",    80),
            ("harga",    "Harga Jual",  120),
        ]
        for col, text, width in headings:
            tree.heading(col, text=text)
            tree.column(col, width=width,
                        anchor="center" if col in ("id", "kode", "stok", "min") else "w")

        tree.tag_configure("menipis", background="#FDECEC", foreground=C["accent_red"])
        tree.tag_configure("aman",    background=C["tree_bg"])
        tree.tag_configure("even",    background=C["tree_even"])

        for i, b in enumerate(data_barang):
            if b['stok'] <= b['stok_minimum']:
                tag = "menipis"
            elif i % 2 == 0:
                tag = "even"
            else:
                tag = "aman"
            tree.insert("", "end", values=(
                b['id_barang'], b['kode_barang'], b['nama_barang'],
                b['kategori'], b['supplier'], b['stok'], b['stok_minimum'],
                f"Rp {b['harga_jual']:,.0f}"
            ), tags=(tag,))

        sb_tree = ttk.Scrollbar(tbl_card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb_tree.set)
        tree.grid(row=1, column=0, sticky="nsew", padx=(22, 0), pady=(14, 22))
        sb_tree.grid(row=1, column=1, sticky="ns", padx=(0, 12), pady=(14, 22))

    def _kartu_stat(self, parent, col, icon, judul, nilai, satuan, clr, bg_clr,
                    solid=False):
        if solid:
            card_bg, border = C["accent_purple"], C["accent_purple"]
            icon_bg, judul_clr = "#A33A4C", "#F3D2D7"
            nilai_clr, satuan_clr = "white", "#F3D2D7"
        else:
            card_bg, border = C["card_bg"], C["border"]
            icon_bg, judul_clr = bg_clr, C["text_muted"]
            nilai_clr, satuan_clr = clr, C["text_muted"]

        card = ctk.CTkFrame(parent, corner_radius=20, fg_color=card_bg,
                            border_width=1, border_color=border)
        card.grid(row=0, column=col, sticky="nsew", padx=7)

        top_f = ctk.CTkFrame(card, fg_color="transparent")
        top_f.pack(fill="x", padx=22, pady=(22, 12))

        icon_box = ctk.CTkFrame(top_f, width=50, height=50, corner_radius=15,
                                fg_color=icon_bg)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text=icon, font=ctk.CTkFont(size=23)).place(
            relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text=judul,
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=judul_clr).pack(anchor="w", padx=22)

        val_f = ctk.CTkFrame(card, fg_color="transparent")
        val_f.pack(anchor="w", padx=22, pady=(4, 22))
        ctk.CTkLabel(val_f, text=nilai,
                     font=ctk.CTkFont(family=FONT, size=34, weight="bold"),
                     text_color=nilai_clr).pack(side="left")
        ctk.CTkLabel(val_f, text=f" {satuan}",
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=satuan_clr).pack(side="left", anchor="s", pady=(0, 6))

    # ══════════════════════════════════════════════════════════════════════════
    # TAMBAH BARANG
    # ══════════════════════════════════════════════════════════════════════════
    def _tampilkan_tambah_barang(self):
        self._bersihkan()
        self._page_header("Tambah Barang Baru", "Daftarkan master barang ke dalam sistem")

        body = ctk.CTkScrollableFrame(self.main_frame, fg_color=C["bg"],
                                      scrollbar_button_color=C["border"])
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(body, corner_radius=20, fg_color=C["card_bg"],
                            border_width=1, border_color=C["border"])
        form.grid(row=0, column=0, sticky="ew", padx=36, pady=26)
        form.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(form, text="📋  Form Pendaftaran Barang",
                     font=ctk.CTkFont(family=FONT, size=17, weight="bold"),
                     text_color=C["text_primary"]
                     ).grid(row=0, column=0, columnspan=2, sticky="w", padx=26, pady=(26, 6))
        ctk.CTkFrame(form, height=1, fg_color=C["border"]).grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=26, pady=(8, 10))

        fields = {}
        input_list = [
            ("Kode Barang",            "kode",     "Contoh: BRG002",       2, 0),
            ("Nama Barang",            "nama",     "Nama lengkap barang",   2, 1),
            ("ID Kategori",            "kategori", "Contoh: 1",             3, 0),
            ("ID Supplier (0 = none)", "supplier", "Contoh: 1",             3, 1),
            ("Stok Awal",              "stok",     "Jumlah unit awal",      4, 0),
            ("Batas Stok Minimum",     "min",      "Trigger peringatan",    4, 1),
            ("Harga Beli (Rp)",        "h_beli",   "Contoh: 50000",         5, 0),
            ("Harga Jual (Rp)",        "h_jual",   "Contoh: 75000",         5, 1),
        ]
        for label_text, key, ph, r, c in input_list:
            f = ctk.CTkFrame(form, fg_color="transparent")
            f.grid(row=r, column=c, sticky="ew", padx=22, pady=8)
            ctk.CTkLabel(f, text=label_text,
                         font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                         text_color=C["text_primary"]).pack(anchor="w")
            e = ctk.CTkEntry(f, height=44, placeholder_text=ph,
                             fg_color=C["input_bg"],
                             border_color=C["input_border"],
                             border_width=1, corner_radius=12,
                             text_color=C["text_primary"],
                             placeholder_text_color=C["text_light"],
                             font=ctk.CTkFont(family=FONT, size=13))
            e.pack(fill="x", pady=(5, 0))
            _fokus(e)
            fields[key] = e

        def simpan():
            try:
                sukses, pesan = tambah_barang_gui(
                    fields["kode"].get().strip(), fields["nama"].get().strip(),
                    int(fields["kategori"].get()), int(fields["supplier"].get()),
                    int(fields["stok"].get()), int(fields["min"].get()),
                    float(fields["h_beli"].get()), float(fields["h_jual"].get()))
                if sukses:
                    messagebox.showinfo("Berhasil ✅", pesan)
                    self._tampilkan_dashboard()
                else:
                    messagebox.showerror("Gagal", pesan)
            except ValueError:
                messagebox.showerror("Input Error",
                                     "Kolom angka (ID, Stok, Harga) harus diisi dengan angka yang valid!")

        ctk.CTkButton(
            form, text="💾  Simpan Data Barang", height=50, corner_radius=14,
            fg_color=C["ok"], hover_color=C["ok_hover"],
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=simpan
        ).grid(row=6, column=0, columnspan=2, padx=22, pady=(12, 26), sticky="ew")

    # ══════════════════════════════════════════════════════════════════════════
    # TRANSAKSI
    # ══════════════════════════════════════════════════════════════════════════
    def _tampilkan_transaksi(self):
        self._bersihkan()
        self._page_header("Transaksi Stok", "Catat mutasi barang masuk atau keluar")

        body = ctk.CTkScrollableFrame(self.main_frame, fg_color=C["bg"],
                                      scrollbar_button_color=C["border"])
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(body, corner_radius=20, fg_color=C["card_bg"],
                            border_width=1, border_color=C["border"])
        card.grid(row=0, column=0, sticky="ew", padx=100, pady=28)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text="📦  Pencatatan Transaksi Masuk / Keluar",
                     font=ctk.CTkFont(family=FONT, size=17, weight="bold"),
                     text_color=C["text_primary"]
                     ).pack(anchor="w", padx=30, pady=(26, 12))

        # Badge petugas
        badge_f = ctk.CTkFrame(card, corner_radius=14,
                               fg_color=C["tint_maroon"],
                               border_width=1, border_color="#F0C7CD")
        badge_f.pack(fill="x", padx=30, pady=(0, 22))
        ctk.CTkLabel(badge_f,
                     text=f"🧑‍💼  Petugas: {self.user_data['nama_lengkap']}  "
                          f"(ID: {self.user_data['id_pengguna']})",
                     font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
                     text_color=C["accent_purple"]).pack(padx=16, pady=11)

        # Jenis transaksi
        ctk.CTkLabel(card, text="Jenis Transaksi",
                     font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                     text_color=C["text_primary"]).pack(anchor="w", padx=30)
        jenis_var = ctk.StringVar(value="Masuk")

        def _atur_jenis(_=None):
            # Masuk -> hijau (teks putih) | Keluar -> kuning (teks gelap)
            aktif = jenis_var.get()
            masuk = aktif.lower() == "masuk"
            seg_jenis.configure(
                selected_color=C["ok"] if masuk else C["warn"],
                selected_hover_color=C["ok_hover"] if masuk else C["warn_hover"])
            for nilai, tombol in seg_jenis._buttons_dict.items():
                if nilai == aktif:
                    warna = "white" if masuk else C["warn_text"]
                else:
                    warna = C["text_primary"]
                tombol.configure(text_color=warna)

        seg_jenis = ctk.CTkSegmentedButton(
            card, values=["Masuk", "Keluar"], variable=jenis_var, height=44,
            corner_radius=12,
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            selected_color=C["ok"], selected_hover_color=C["ok_hover"],
            unselected_color=C["card_soft"], unselected_hover_color="#F1DAD8",
            text_color=C["text_primary"],
            command=_atur_jenis
        )
        seg_jenis.pack(fill="x", padx=30, pady=(6, 22))
        _atur_jenis()

        def _lbl_entry(label, ph):
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                         text_color=C["text_primary"]).pack(anchor="w", padx=30)
            e = ctk.CTkEntry(card, height=44, placeholder_text=ph,
                             fg_color=C["input_bg"],
                             border_color=C["input_border"],
                             border_width=1, corner_radius=12,
                             text_color=C["text_primary"],
                             placeholder_text_color=C["text_light"],
                             font=ctk.CTkFont(family=FONT, size=13))
            e.pack(fill="x", padx=30, pady=(6, 18))
            _fokus(e)
            return e

        e_id  = _lbl_entry("ID Barang",           "Masukkan ID Barang (Contoh: 1)")
        e_jml = _lbl_entry("Jumlah Unit",          "Jumlah unit yang diproses")
        e_ket = _lbl_entry("Keterangan / Catatan", "Contoh: Restok supplier / Penjualan toko")

        def proses():
            try:
                sukses, pesan = catat_transaksi_gui(
                    int(e_id.get()), self.user_data['id_pengguna'],
                    jenis_var.get().lower(), int(e_jml.get()), e_ket.get().strip())
                if sukses:
                    messagebox.showinfo("Transaksi Sukses ✅", pesan)
                    self._tampilkan_dashboard()
                else:
                    messagebox.showerror("Transaksi Gagal", pesan)
            except ValueError:
                messagebox.showerror("Error", "ID Barang dan Jumlah Unit harus berupa angka!")

        ctk.CTkButton(
            card, text="✅  Proses Transaksi Stok", height=50, corner_radius=14,
            fg_color=C["ok"], hover_color=C["ok_hover"],
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=proses
        ).pack(fill="x", padx=30, pady=(4, 30))

    # ══════════════════════════════════════════════════════════════════════════
    # RIWAYAT TRANSAKSI
    # ══════════════════════════════════════════════════════════════════════════
    def _tampilkan_riwayat(self):
        self._bersihkan()
        self._page_header("Riwayat Transaksi", "Log lengkap seluruh mutasi barang masuk & keluar")

        body = ctk.CTkFrame(self.main_frame, fg_color=C["bg"], corner_radius=0)
        body.grid(row=1, column=0, sticky="nsew", padx=24, pady=24)
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)

        tbl_card = ctk.CTkFrame(body, corner_radius=20, fg_color=C["card_bg"],
                                border_width=1, border_color=C["border"])
        tbl_card.grid(row=0, column=0, sticky="nsew")
        tbl_card.grid_columnconfigure(0, weight=1)
        tbl_card.grid_rowconfigure(1, weight=1)

        th_f = ctk.CTkFrame(tbl_card, fg_color="transparent")
        th_f.grid(row=0, column=0, sticky="w", padx=22, pady=(20, 0))
        ctk.CTkLabel(th_f, text="Log Audit Transaksi",
                     font=ctk.CTkFont(family=FONT, size=16, weight="bold"),
                     text_color=C["text_primary"]).pack(side="left")

        self._style_tree()
        kolom = ("id", "tanggal", "kode", "nama", "jenis", "jumlah", "petugas", "ket")
        tree = ttk.Treeview(tbl_card, columns=kolom, show="headings",
                            style="Pro.Treeview")

        headings = [
            ("id",      "ID",              45),
            ("tanggal", "Waktu Transaksi", 160),
            ("kode",    "Kode",            90),
            ("nama",    "Nama Barang",     175),
            ("jenis",   "Jenis",           80),
            ("jumlah",  "Jumlah",          70),
            ("petugas", "Petugas",         125),
            ("ket",     "Keterangan",      185),
        ]
        for col, text, width in headings:
            tree.heading(col, text=text)
            tree.column(col, width=width,
                        anchor="center" if col in ("id", "kode", "jenis", "jumlah") else "w")

        tree.tag_configure("masuk",  foreground=C["accent_green"])
        tree.tag_configure("keluar", foreground=C["accent_red"])
        tree.tag_configure("even",   background=C["tree_even"])

        for i, t in enumerate(ambil_riwayat_transaksi()):
            jenis = t['jenis_transaksi']
            tag = jenis if jenis in ("masuk", "keluar") else ("even" if i % 2 else "")
            tree.insert("", "end", values=(
                t['id_transaksi'], str(t['tanggal_transaksi']), t['kode_barang'],
                t['nama_barang'], t['jenis_transaksi'].upper(), t['jumlah'],
                t['petugas'], t['keterangan']
            ), tags=(tag,))

        sb_v = ttk.Scrollbar(tbl_card, orient="vertical",   command=tree.yview)
        sb_h = ttk.Scrollbar(tbl_card, orient="horizontal",  command=tree.xview)
        tree.configure(yscrollcommand=sb_v.set, xscrollcommand=sb_h.set)

        tree.grid(row=1, column=0, sticky="nsew", padx=(22, 0), pady=(14, 0))
        sb_v.grid(row=1, column=1, sticky="ns",  padx=(0, 10),  pady=(14, 0))
        sb_h.grid(row=2, column=0, sticky="ew",  padx=(22, 0), pady=(0, 18))