import math
import tkinter as tk
import customtkinter as ctk

C = {
    "bg":            "#FFF9F5",
    "navbar_bg":     "#FFFFFF",
    "card_bg":       "#FFFFFF",
    "card_soft":     "#F7E9E7",
    "accent_purple": "#861F31",   
    "accent_hover":  "#6E1828",
    "accent_blue":   "#2563EB",
    "accent_green":  "#059669",
    "accent_orange": "#D97706",
    "accent_red":    "#DC2626",
    "text_primary":  "#211719",
    "text_muted":    "#74676A",
    "text_light":    "#9E9092",
    "border":        "#E7DCDD",
    "footer_bg":     "#FBF3F1",
    # hero
    "hero_top":      "#9A2A3F",
    "hero_bottom":   "#561120",
    "circle_soft":   "#A93C50",
    "ring":          "#BC6072",
    "hero_btn2":     "#A8404F",
    "hero_btn2_h":   "#B94D5E",
    "shadow":        "#3E0C17",
    # warna ikon
    "tint_maroon":   "#F9E3E6",
    "tint_blue":     "#E3ECFD",
    "tint_amber":    "#FDF0DA",
    "tint_green":    "#DDF3EA",
}

FONT = "Segoe UI"


def _lerp_color(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    r = [round(a[i] + (b[i] - a[i]) * t) for i in range(3)]
    return "#%02x%02x%02x" % tuple(r)


def _get_scale(widget):
    """Faktor DPI scaling milik customtkinter (1.0 = 100%)."""
    try:
        return ctk.ScalingTracker.get_widget_scaling(widget)
    except Exception:
        try:
            return widget.winfo_fpixels("1i") / 96
        except Exception:
            return 1.0


def _bind_hover(card, hover_color):
    """Border kartu berubah warna saat kursor di atasnya."""
    def enter(_e):
        card.configure(border_color=hover_color)

    def leave(e):
        w = card.winfo_containing(e.x_root, e.y_root)
        while w is not None:
            if w is card:
                return
            w = getattr(w, "master", None)
        card.configure(border_color=C["border"])

    def bind_all(w):
        try:
            w.bind("<Enter>", enter, add="+")
            w.bind("<Leave>", leave, add="+")
        except Exception:
            pass
        for ch in w.winfo_children():
            bind_all(ch)

    bind_all(card)


# ══════════════════════════════════════════════════════════════════════════════
#  HERO  (Canvas: gradasi + teks + mockup dashboard)
#  Semua koordinat memakai "unit desain" lalu dikali faktor DPI agar tidak
#  bergeser di layar dengan scaling 125% / 150%.
# ══════════════════════════════════════════════════════════════════════════════
class HeroBanner(tk.Canvas):
    def __init__(self, master, on_login_click, on_register_click):
        super().__init__(master, height=520, highlightthickness=0, bd=0,
                         bg=C["hero_bottom"])
        self._hd = None          # tinggi desain yang dibutuhkan
        self._sc = 1.0

        self.btn1 = ctk.CTkButton(
            self, text="🚀  Mulai Kelola Stok", height=50, width=210,
            corner_radius=25, fg_color="white", hover_color=C["card_soft"],
            text_color=C["accent_purple"],
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=on_login_click)
        self.btn2 = ctk.CTkButton(
            self, text="📝  Buat Akun Petugas", height=50, width=210,
            corner_radius=25, fg_color=C["hero_btn2"],
            hover_color=C["hero_btn2_h"], text_color="white",
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=on_register_click)

        self.bind("<Configure>", self._draw)

    # ── helper gambar (koordinat = unit desain) ──────────────────────────────
    def _rr(self, x1, y1, x2, y2, r, **kw):
        s = self._sc
        x1, y1, x2, y2, r = x1 * s, y1 * s, x2 * s, y2 * s, r * s
        r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _oval(self, x1, y1, x2, y2, **kw):
        s = self._sc
        return self.create_oval(x1 * s, y1 * s, x2 * s, y2 * s, **kw)

    def _txt(self, x, y, text, size, weight="normal", width=None, **kw):
        s = self._sc
        if width:
            kw["width"] = width * s
        return self.create_text(
            x * s, y * s, text=text,
            font=(FONT, -max(1, round(size * s)), weight), **kw)

    def _bb(self, item):
        b = self.bbox(item)
        return [v / self._sc for v in b]

    def _corner(self, w, h, r):
        """Potong 4 sudut dengan warna latar agar hero tampak membulat."""
        pts_tl = [(0, 0)]
        for i in range(0, 21):
            t = math.radians(90 * i / 20)
            pts_tl.append((r - r * math.sin(t), r - r * math.cos(t)))
        for fx, fy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            pts = []
            for px, py in pts_tl:
                x = px if fx == 1 else w - px
                y = py if fy == 1 else h - py
                pts += [x * self._sc, y * self._sc]
            self.create_polygon(pts, fill=C["bg"], outline=C["bg"])

    # ── gambar utama ─────────────────────────────────────────────────────────
    def _draw(self, event):
        if event.width < 300:
            return
        self._sc = sc = _get_scale(self)
        d = event.width / sc
        H = event.height / sc
        self.delete("all")

        # Gradasi
        steps = 70
        for i in range(steps):
            col = _lerp_color(C["hero_top"], C["hero_bottom"], i / (steps - 1))
            self.create_rectangle(0, event.height * i / steps, event.width,
                                  event.height * (i + 1) / steps + 1,
                                  fill=col, outline="")

        # Dekorasi lingkaran (sisi kanan)
        self._oval(d * 0.64, -H * 0.55, d * 1.12, H * 0.55,
                   fill=C["circle_soft"], outline="")
        self._oval(d * 0.58, H * 0.40, d * 1.02, H * 1.35,
                   outline=C["ring"], width=2)
        self._oval(d * 0.64, H * 0.55, d * 0.96, H * 1.20,
                   outline=C["ring"], width=1)

        show_mock = d >= 980
        x0 = max(44, d * 0.065)
        colw = d * 0.45 if show_mock else d - 2 * x0

        # Badge
        badge = self._txt(x0 + 16, 74, "✦  Inventory & Stock Management PRO",
                          11, "bold", fill="white", anchor="w")
        bx1, by1, bx2, by2 = self._bb(badge)
        pill = self._rr(bx1 - 16, by1 - 8, bx2 + 16, by2 + 8, 16,
                        fill="#B54A5E", outline="")
        self.tag_lower(pill, badge)

        # Judul
        tsize = min(54, max(30, colw / 14.5))
        t = self._txt(x0, 112, "Kelola Stok Gudang\nSecara Cerdas & Real-Time",
                      tsize, "bold", fill="white", anchor="nw", justify="left",
                      width=colw)
        y = self._bb(t)[3] + 18

        # Subjudul
        s = self._txt(
            x0, y,
            "Pantau barang, lacak transaksi masuk & keluar, dan dapatkan "
            "peringatan stok menipis secara otomatis — semua dalam satu platform.",
            15, fill="#F6E9EB", anchor="nw", justify="left", width=min(colw, 520))
        y = self._bb(s)[3] + 30

        # Tombol CTA
        self.btn1.update_idletasks()
        w1 = self.btn1.winfo_reqwidth() / sc
        h1 = self.btn1.winfo_reqheight() / sc
        bgc = _lerp_color(C["hero_top"], C["hero_bottom"], min(1, (y + h1 / 2) / H))
        self.btn1.configure(bg_color=bgc)
        self.btn2.configure(bg_color=bgc)
        self.create_window(x0 * sc, y * sc, window=self.btn1, anchor="nw")
        self.create_window((x0 + w1 + 14) * sc, y * sc, window=self.btn2, anchor="nw")
        y += h1 + 22

        # Baris kepercayaan
        tr = self._txt(x0 + 4, y, "Berbasis desktop   •   Terintegrasi MySQL",
                       12, fill="#E6BCC3", anchor="nw")
        y = self._bb(tr)[3]

        # Tinggi yang dibutuhkan (hindari konten terpotong)
        need = max(480, y + 64)
        if self._hd is None or abs(need - self._hd) > 1:
            self._hd = need
            self.configure(height=round(need * sc))

        # Mockup dashboard
        if show_mock:
            self._mock(d, H)

        self._corner(event.width / sc, event.height / sc, 28)

    def _mock(self, d, H):
        mw = min(480, d * 0.38)
        mh = 310
        x = d - mw - max(44, d * 0.07)
        y = (H - mh) / 2

        # Bayangan + kartu
        self._rr(x + 8, y + 16, x + mw + 8, y + mh + 16, 24,
                 fill=C["shadow"], outline="")
        self._rr(x, y, x + mw, y + mh, 24, fill="white", outline="")

        # Dot jendela + judul
        for i, col in enumerate(("#F2B8B5", "#F7D9A0", "#BFE3CC")):
            cx = x + 26 + i * 16
            self._oval(cx - 4.5, y + 24 - 4.5, cx + 4.5, y + 24 + 4.5,
                       fill=col, outline="")
        self._txt(x + 82, y + 24, "Ringkasan Stok", 12, "bold",
                  fill=C["text_primary"], anchor="w")

        # Tiga tile angka
        gap = 10
        tw = (mw - 48 - 2 * gap) / 3
        tiles = [("Total barang", "1.248", C["text_primary"]),
                 ("Masuk", "+86", C["accent_green"]),
                 ("Keluar", "−42", C["accent_purple"])]
        for i, (lbl, val, col) in enumerate(tiles):
            tx = x + 24 + i * (tw + gap)
            ty = y + 52
            self._rr(tx, ty, tx + tw, ty + 66, 14, fill=C["card_soft"], outline="")
            self._txt(tx + 12, ty + 16, lbl, 10, fill=C["text_muted"], anchor="w")
            self._txt(tx + 12, ty + 42, val, 19, "bold", fill=col, anchor="w")

        # Grafik batang
        self._txt(x + 24, y + 144, "Transaksi 7 hari terakhir", 10,
                  fill=C["text_muted"], anchor="w")
        data = [38, 62, 48, 80, 56, 96, 70]
        n = len(data)
        bgap = 10
        bw = (mw - 48 - (n - 1) * bgap) / n
        base = y + mh - 26
        for i, v in enumerate(data):
            bx = x + 24 + i * (bw + bgap)
            col = C["accent_purple"] if i == 5 else "#E9C8CD"
            self._rr(bx, base - v, bx + bw, base, 6, fill=col, outline="")

        # Chip melayang
        cx, cy = x - 40, y + mh - 78
        self._rr(cx, cy, cx + 214, cy + 46, 23, fill="white", outline="")
        self._oval(cx + 8, cy + 8, cx + 38, cy + 38, fill=C["tint_amber"], outline="")
        self._txt(cx + 23, cy + 23, "⚠", 13, fill=C["accent_orange"])
        self._txt(cx + 48, cy + 23, "5 barang hampir habis", 11, "bold",
                  fill=C["text_primary"], anchor="w")

        cx2, cy2 = x + mw - 150, y - 22
        self._rr(cx2, cy2, cx2 + 184, cy2 + 40, 20, fill="#E4F6EB", outline="")
        self._txt(cx2 + 92, cy2 + 20, "✓  Transaksi tercatat", 11, "bold",
                  fill=C["accent_green"])


# ══════════════════════════════════════════════════════════════════════════════
#  LANDING PAGE
# ══════════════════════════════════════════════════════════════════════════════
class LandingPageFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_click, on_register_click):
        super().__init__(master, corner_radius=0, fg_color=C["bg"])
        self.on_login_click = on_login_click
        self.on_register_click = on_register_click

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._buat_navbar()
        self._buat_konten()
        self._buat_footer()

    # ── NAVBAR ────────────────────────────────────────────────────────────────
    def _buat_navbar(self):
        nav = ctk.CTkFrame(self, height=68, corner_radius=0,
                           fg_color=C["navbar_bg"],
                           border_width=1, border_color=C["border"])
        nav.grid(row=0, column=0, sticky="ew")
        nav.grid_columnconfigure(1, weight=1)
        nav.grid_propagate(False)

        brand_f = ctk.CTkFrame(nav, fg_color="transparent")
        brand_f.grid(row=0, column=0, padx=28, pady=14, sticky="w")

        logo_box = ctk.CTkFrame(brand_f, width=38, height=38, corner_radius=10,
                                fg_color=C["accent_orange"])
        logo_box.pack(side="left", padx=(0, 10))
        logo_box.pack_propagate(False)
        ctk.CTkLabel(logo_box, text="📦", font=ctk.CTkFont(size=18)).place(
            relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(brand_f, text="Stock Manager PRO",
                     font=ctk.CTkFont(family=FONT, size=17, weight="bold"),
                     text_color=C["accent_purple"]).pack(side="left")

        btn_f = ctk.CTkFrame(nav, fg_color="transparent")
        btn_f.grid(row=0, column=2, padx=28, sticky="e")

        ctk.CTkButton(
            btn_f, text="Masuk", width=110, height=38, corner_radius=19,
            fg_color="transparent", border_width=1, border_color=C["accent_purple"],
            text_color=C["accent_purple"], hover_color=C["card_soft"],
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            command=self.on_login_click
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_f, text="Daftar Sekarang", width=145, height=38, corner_radius=19,
            fg_color=C["accent_purple"], hover_color=C["accent_hover"],
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            command=self.on_register_click
        ).pack(side="left")

    # ── helper judul seksi ────────────────────────────────────────────────────
    def _judul_seksi(self, parent, row, judul, sub):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=row, column=0, pady=(12, 22))
        ctk.CTkLabel(f, text=judul,
                     font=ctk.CTkFont(family=FONT, size=28, weight="bold"),
                     text_color=C["text_primary"]).pack()
        ctk.CTkLabel(f, text=sub,
                     font=ctk.CTkFont(family=FONT, size=14),
                     text_color=C["text_muted"]).pack(pady=(4, 0))

    # ── KONTEN ────────────────────────────────────────────────────────────────
    def _buat_konten(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=C["bg"],
            scrollbar_button_color=C["border"],
            scrollbar_button_hover_color=C["accent_purple"])
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # HERO
        HeroBanner(scroll, self.on_login_click, self.on_register_click).grid(
            row=0, column=0, sticky="ew", padx=28, pady=(20, 44))

        # FITUR
        self._judul_seksi(scroll, 1, "Fitur Utama",
                          "Semua yang dibutuhkan untuk mengelola gudang, dalam satu aplikasi.")

        fitur_f = ctk.CTkFrame(scroll, fg_color="transparent")
        fitur_f.grid(row=2, column=0, sticky="ew", padx=36, pady=(0, 52))
        fitur_f.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="fitur")

        fitur = [
            ("📦", "Master Barang",  "Kelola semua item dengan mudah",
             C["tint_maroon"], C["accent_purple"]),
            ("🔄", "Transaksi Live", "Catat masuk & keluar real-time",
             C["tint_blue"], C["accent_blue"]),
            ("⚠️", "Alert Stok",     "Notifikasi batas stok minimum",
             C["tint_amber"], C["accent_orange"]),
            ("📜", "Audit Log",      "Riwayat transaksi per petugas",
             C["tint_green"], C["accent_green"]),
        ]
        for i, (icon, judul, sub, tint, clr) in enumerate(fitur):
            card = ctk.CTkFrame(fitur_f, corner_radius=20, fg_color=C["card_bg"],
                                border_width=1, border_color=C["border"])
            card.grid(row=0, column=i, sticky="nsew", padx=8)

            icon_box = ctk.CTkFrame(card, width=58, height=58, corner_radius=18,
                                    fg_color=tint)
            icon_box.pack(padx=24, pady=(26, 16), anchor="w")
            icon_box.pack_propagate(False)
            ctk.CTkLabel(icon_box, text=icon, font=ctk.CTkFont(size=24)).place(
                relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(card, text=judul,
                         font=ctk.CTkFont(family=FONT, size=16, weight="bold"),
                         text_color=C["text_primary"]).pack(anchor="w", padx=24)
            ctk.CTkLabel(card, text=sub,
                         font=ctk.CTkFont(family=FONT, size=13),
                         text_color=C["text_muted"], justify="left",
                         wraplength=180).pack(anchor="w", padx=24, pady=(6, 28))
            _bind_hover(card, clr)

        # CARA MEMULAI
        self._judul_seksi(scroll, 3, "Cara Memulai",
                          "Tiga langkah, langsung bisa dipakai.")

        langkah_f = ctk.CTkFrame(scroll, fg_color="transparent")
        langkah_f.grid(row=4, column=0, sticky="ew", padx=36, pady=(0, 52))
        langkah_f.grid_columnconfigure((0, 1, 2), weight=1, uniform="langkah")

        langkah = [
            ("Buat akun petugas", "Daftar, lalu masuk sebagai petugas gudang."),
            ("Catat barang & transaksi", "Input master barang, lalu catat barang masuk dan keluar."),
            ("Pantau stok", "Lihat stok terkini dan terima peringatan sebelum habis."),
        ]
        for i, (judul, sub) in enumerate(langkah):
            card = ctk.CTkFrame(langkah_f, corner_radius=20, fg_color=C["card_bg"],
                                border_width=1, border_color=C["border"])
            card.grid(row=0, column=i, sticky="nsew", padx=8)

            ctk.CTkLabel(card, text=str(i + 1), width=42, height=42, corner_radius=21,
                         fg_color=C["accent_purple"], text_color="white",
                         font=ctk.CTkFont(family=FONT, size=17, weight="bold")
                         ).pack(anchor="w", padx=26, pady=(26, 14))
            ctk.CTkLabel(card, text=judul,
                         font=ctk.CTkFont(family=FONT, size=16, weight="bold"),
                         text_color=C["text_primary"]).pack(anchor="w", padx=26)
            ctk.CTkLabel(card, text=sub,
                         font=ctk.CTkFont(family=FONT, size=13),
                         text_color=C["text_muted"], justify="left",
                         wraplength=280).pack(anchor="w", padx=26, pady=(6, 28))
            _bind_hover(card, C["accent_purple"])

        # TENTANG
        about = ctk.CTkFrame(scroll, corner_radius=24, fg_color=C["card_soft"],
                             border_width=1, border_color=C["border"])
        about.grid(row=5, column=0, sticky="ew", padx=44, pady=(0, 52))
        about.grid_columnconfigure(0, weight=3, uniform="about")
        about.grid_columnconfigure(1, weight=2, uniform="about")

        kiri = ctk.CTkFrame(about, fg_color="transparent")
        kiri.grid(row=0, column=0, sticky="nsew", padx=(36, 18), pady=34)

        ctk.CTkLabel(kiri, text="Tentang Sistem",
                     font=ctk.CTkFont(family=FONT, size=24, weight="bold"),
                     text_color=C["text_primary"]).pack(anchor="w", pady=(0, 12))

        deskripsi = (
            "Stock Manager PRO adalah aplikasi manajemen inventaris berbasis desktop yang terintegrasi "
            "dengan basis data MySQL. Dirancang untuk operasional gudang dan toko skala kecil hingga menengah — "
            "mendata master barang, melacak supplier, mencatat transaksi masuk/keluar secara otomatis, "
            "serta memberikan notifikasi dini saat stok mencapai batas minimum."
        )
        desc_lbl = ctk.CTkLabel(kiri, text=deskripsi,
                                font=ctk.CTkFont(family=FONT, size=14),
                                text_color=C["text_muted"],
                                wraplength=500, justify="left")
        desc_lbl.pack(anchor="w")
        kiri.bind("<Configure>", lambda e: desc_lbl.configure(
            wraplength=max(240, int(e.width / _get_scale(kiri)) - 8)))

        kanan = ctk.CTkFrame(about, corner_radius=18, fg_color=C["card_bg"],
                             border_width=1, border_color=C["border"])
        kanan.grid(row=0, column=1, sticky="nsew", padx=(18, 36), pady=30)

        poin = [
            "Master barang & data supplier",
            "Transaksi masuk/keluar otomatis",
            "Notifikasi saat stok mencapai batas minimum",
            "Terintegrasi dengan basis data MySQL",
        ]
        for i, teks in enumerate(poin):
            row = ctk.CTkFrame(kanan, fg_color="transparent")
            row.pack(fill="x", padx=22, pady=(22 if i == 0 else 8, 22 if i == len(poin) - 1 else 0))
            ctk.CTkLabel(row, text="✓", width=26, height=26, corner_radius=13,
                         fg_color=C["tint_green"], text_color=C["accent_green"],
                         font=ctk.CTkFont(family=FONT, size=12, weight="bold")
                         ).pack(side="left", padx=(0, 12))
            ctk.CTkLabel(row, text=teks, justify="left", anchor="w", wraplength=240,
                         font=ctk.CTkFont(family=FONT, size=13),
                         text_color=C["text_primary"]).pack(side="left", fill="x")

        # CTA PENUTUP
        cta = ctk.CTkFrame(scroll, corner_radius=28, fg_color=C["accent_purple"])
        cta.grid(row=6, column=0, sticky="ew", padx=44, pady=(0, 40))

        ctk.CTkLabel(cta, text="Siap merapikan stok gudang Anda?",
                     font=ctk.CTkFont(family=FONT, size=28, weight="bold"),
                     text_color="white").pack(pady=(40, 6))
        ctk.CTkLabel(cta, text="Buat akun petugas dan mulai catat transaksi hari ini.",
                     font=ctk.CTkFont(family=FONT, size=14),
                     text_color="#F6E9EB").pack()

        cta_btn = ctk.CTkFrame(cta, fg_color="transparent")
        cta_btn.pack(pady=(24, 40))
        ctk.CTkButton(
            cta_btn, text="Daftar Sekarang", width=170, height=48, corner_radius=24,
            fg_color="white", hover_color=C["card_soft"],
            text_color=C["accent_purple"],
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=self.on_register_click).pack(side="left", padx=6)
        ctk.CTkButton(
            cta_btn, text="Masuk", width=130, height=48, corner_radius=24,
            fg_color="transparent", border_width=2, border_color="white",
            text_color="white", hover_color=C["hero_btn2"],
            font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            command=self.on_login_click).pack(side="left", padx=6)

    # ── FOOTER ────────────────────────────────────────────────────────────────
    def _buat_footer(self):
        footer = ctk.CTkFrame(self, height=54, corner_radius=0,
                              fg_color=C["footer_bg"],
                              border_width=1, border_color=C["border"])
        footer.grid(row=2, column=0, sticky="ew")
        footer.grid_propagate(False)
        footer.grid_columnconfigure(0, weight=1)
        footer.grid_rowconfigure(0, weight=1)

        ctk.CTkLabel(
            footer,
            text="© 2026 Stock Manager PRO  •  D4 Teknologi Rekayasa Komputer – Polines",
            font=ctk.CTkFont(family=FONT, size=12),
            text_color=C["text_muted"]
        ).grid(row=0, column=0)