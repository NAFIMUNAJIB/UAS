import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from auth import login_user, register_user

C = {
    "bg":            "#FFF9F5",
    "left_panel":    "#741B2A",
    "grad_top":      "#8F2335",
    "grad_bottom":   "#46101B",
    "ring":          "#A8465A",
    "circle_soft":   "#99303F",
    "card_bg":       "#FFFFFF",
    "card_soft":     "#F7E9E7",
    "accent_purple": "#861F31",
    "accent_hover":  "#6E1828",
    "accent_blue":   "#2563EB",
    "accent_green":  "#861F31",
    "accent_orange": "#D97706",
    "accent_red":    "#DC2626",
    "err_bg":        "#FDECEC",
    "text_primary":  "#211719",
    "text_muted":    "#74676A",
    "text_light":    "#9E9092",
    "border":        "#E7DCDD",
    "input_bg":      "#FFFFFF",
    "input_border":  "#DED5D5",
}

FONT = "Segoe UI"
FORM_WIDTH = 400


def _lerp_color(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    r = [round(a[i] + (b[i] - a[i]) * t) for i in range(3)]
    return "#%02x%02x%02x" % tuple(r)

# ──────────────────────────────────────────────────────────────────────────────
#  Panel kiri gradasi
# ──────────────────────────────────────────────────────────────────────────────
class BrandPanel(tk.Canvas):
    def __init__(self, master, title, subtitle):
        super().__init__(master, highlightthickness=0, bd=0, bg=C["left_panel"])
        self.title, self.subtitle = title, subtitle
        self.bind("<Configure>", self._draw)

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _draw(self, event):
        w, h = event.width, event.height
        if w < 50 or h < 50:
            return
        self.delete("all")

        steps = 60
        for i in range(steps):
            col = _lerp_color(C["grad_top"], C["grad_bottom"], i / (steps - 1))
            self.create_rectangle(0, h * i / steps, w, h * (i + 1) / steps + 1,
                                  fill=col, outline="")

        self.create_oval(w * 0.55, -h * 0.10, w * 1.30, h * 0.28,
                         fill=C["circle_soft"], outline="")
        self.create_oval(-w * 0.45, h * 0.62, w * 0.55, h * 1.30,
                         outline=C["ring"], width=2)
        self.create_oval(-w * 0.30, h * 0.72, w * 0.40, h * 1.20,
                         outline=C["ring"], width=1)

        pad = 44
        self._round_rect(pad, pad, pad + 38, pad + 38, 9, fill=C["accent_orange"])
        self.create_text(pad + 19, pad + 19, text="📦", font=(FONT, 15))
        self.create_text(pad + 50, pad + 19, text="Stock Manager PRO", anchor="w",
                         fill="white", font=(FONT, 16, "bold"))

        size = max(24, min(38, int(w / 11)))
        t = self.create_text(pad, h * 0.27, text=self.title, anchor="nw",
                             fill="white", font=(FONT, size, "bold"),
                             width=w - pad * 2)
        y = self.bbox(t)[3] + 16
        self.create_text(pad, y, text=self.subtitle, anchor="nw",
                         fill="#F5E8E9", font=(FONT, 13), width=w - pad * 2)


# ──────────────────────────────────────────────────────────────────────────────
#  Komponen form
# ──────────────────────────────────────────────────────────────────────────────
class Banner(ctk.CTkFrame):
    """Kotak tempat pesan error (menggantikan label error biasa)."""

    def __init__(self, master):
        super().__init__(master, corner_radius=10, border_width=1,
                         fg_color=C["err_bg"], border_color=C["accent_red"])
        self.lbl = ctk.CTkLabel(self, text="", wraplength=FORM_WIDTH - 40,
                                justify="left", anchor="w",
                                text_color=C["accent_red"],
                                font=ctk.CTkFont(family=FONT, size=12, weight="bold"))
        self.lbl.pack(fill="x", padx=12, pady=8)

    def show(self, msg):
        self.lbl.configure(text=msg)
        self.grid()

    def hide(self):
        self.lbl.configure(text="")
        self.grid_remove()


def make_field(parent, label, placeholder, is_pass=False):
    """Mengembalikan (wrapper_frame, entry)."""
    wrap = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(wrap, text=label,
                 font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                 text_color=C["text_primary"]).pack(anchor="w", pady=(0, 5))

    holder = ctk.CTkFrame(wrap, fg_color="transparent")
    holder.pack(fill="x")

    entry = ctk.CTkEntry(
        holder, height=46, placeholder_text=placeholder,
        show="*" if is_pass else "",
        fg_color=C["input_bg"], border_color=C["input_border"],
        border_width=1, corner_radius=12,
        text_color=C["text_primary"], placeholder_text_color=C["text_light"],
        font=ctk.CTkFont(family=FONT, size=13))
    entry.pack(fill="x")

    if is_pass:
        def toggle():
            hidden = entry.cget("show") == "*"
            entry.configure(show="" if hidden else "*")
            eye.configure(text="🙈" if hidden else "👁")

        eye = ctk.CTkButton(holder, text="👁", width=34, height=30, corner_radius=8,
                            fg_color="transparent", hover_color=C["card_soft"],
                            text_color=C["text_muted"],
                            font=ctk.CTkFont(size=15), command=toggle)
        eye.place(relx=1.0, x=-8, rely=0.5, anchor="e")

    entry.bind("<FocusIn>",
               lambda e: entry.configure(border_color=C["accent_purple"], border_width=2),
               add="+")
    entry.bind("<FocusOut>",
               lambda e: entry.configure(border_color=C["input_border"], border_width=1),
               add="+")
    return wrap, entry


def make_button(parent, text, command):
    return ctk.CTkButton(
        parent, text=text, height=48, corner_radius=12,
        fg_color=C["accent_purple"], hover_color=C["accent_hover"],
        font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
        command=command)


def back_button(parent, command):
    return ctk.CTkButton(
        parent, text="← Beranda", width=110, height=32, corner_radius=16,
        fg_color="transparent", border_width=1, border_color=C["border"],
        text_color=C["text_muted"], hover_color=C["card_soft"],
        font=ctk.CTkFont(family=FONT, size=12), command=command)


def layout_two_columns(frame, left_title, left_subtitle):
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=1)

    inner = ctk.CTkFrame(frame, corner_radius=0, fg_color="transparent")
    inner.grid(row=0, column=0, sticky="nsew")
    inner.grid_columnconfigure(0, weight=4, uniform="cols")
    inner.grid_columnconfigure(1, weight=6, uniform="cols")
    inner.grid_rowconfigure(0, weight=1)

    BrandPanel(inner, left_title, left_subtitle).grid(row=0, column=0, sticky="nsew")

    right = ctk.CTkFrame(inner, corner_radius=0, fg_color=C["bg"])
    right.grid(row=0, column=1, sticky="nsew")
    return right


# ══════════════════════════════════════════════════════════════════════════════
#  LOGIN FRAME
# ══════════════════════════════════════════════════════════════════════════════
class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success, on_go_register, on_back_landing):
        super().__init__(master, corner_radius=0, fg_color=C["bg"])
        self.on_login_success = on_login_success
        self.on_go_register = on_go_register
        self.on_back_landing = on_back_landing

        right = layout_two_columns(
            self,
            "Selamat datang\nkembali",
            "Masuk untuk melanjutkan mengelola stok\n"
            "dan memantau transaksi inventaris.")
        right.grid_rowconfigure((0, 2), weight=1)
        right.grid_columnconfigure((0, 2), weight=1)
        right.grid_columnconfigure(1, minsize=FORM_WIDTH)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.grid(row=1, column=1, sticky="ew", padx=24, pady=30)
        form.grid_columnconfigure(0, weight=1)

        back_button(form, self.on_back_landing).grid(
            row=0, column=0, sticky="w", pady=(0, 30))

        ctk.CTkLabel(form, text="Masuk ke Akun",
                     font=ctk.CTkFont(family=FONT, size=30, weight="bold"),
                     text_color=C["text_primary"]).grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(form, text="Gunakan username dan password Anda",
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=C["text_muted"]).grid(
            row=2, column=0, sticky="w", pady=(2, 22))

        self.error_lbl = Banner(form)
        self.error_lbl.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        self.error_lbl.hide()

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.grid(row=4, column=0, sticky="ew")

        w, self.e_user = make_field(fields, "Username", "Masukkan username Anda")
        w.pack(fill="x", pady=(0, 14))
        w, self.e_pass = make_field(fields, "Password", "Masukkan password Anda",
                                    is_pass=True)
        w.pack(fill="x", pady=(0, 22))

        make_button(fields, "Masuk ke Dashboard →", self._proses_login).pack(
            fill="x", pady=(0, 20))

        div_f = ctk.CTkFrame(fields, fg_color="transparent")
        div_f.pack(fill="x", pady=(0, 14))
        ctk.CTkFrame(div_f, height=1, fg_color=C["border"]).pack(
            side="left", fill="x", expand=True, pady=8)
        ctk.CTkLabel(div_f, text="  atau  ",
                     font=ctk.CTkFont(family=FONT, size=11),
                     text_color=C["text_light"]).pack(side="left")
        ctk.CTkFrame(div_f, height=1, fg_color=C["border"]).pack(
            side="left", fill="x", expand=True, pady=8)

        link_f = ctk.CTkFrame(fields, fg_color="transparent")
        link_f.pack()
        ctk.CTkLabel(link_f, text="Belum punya akun?",
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=C["text_muted"]).pack(side="left")
        ctk.CTkButton(
            link_f, text=" Daftar Sekarang", width=130, height=28,
            fg_color="transparent", text_color=C["accent_purple"],
            hover_color=C["card_soft"],
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            command=self.on_go_register).pack(side="left")

    def _proses_login(self):
        sukses, pesan, user_data = login_user(
            self.e_user.get().strip(), self.e_pass.get().strip())
        if sukses:
            self.error_lbl.hide()
            messagebox.showinfo("Login Berhasil ✅", pesan)
            self.on_login_success(user_data)
        else:
            self.error_lbl.show(f"⚠️  {pesan}")


# ══════════════════════════════════════════════════════════════════════════════
#  REGISTER FRAME
# ══════════════════════════════════════════════════════════════════════════════
class RegisterFrame(ctk.CTkFrame):
    def __init__(self, master, on_go_login, on_back_landing):
        super().__init__(master, corner_radius=0, fg_color=C["bg"])
        self.on_go_login = on_go_login
        self.on_back_landing = on_back_landing

        right = layout_two_columns(
            self,
            "Mulai bersama\nkami",
            "Buat akun petugas untuk mulai mengelola\n"
            "inventaris dengan mudah.")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(
            right, fg_color="transparent",
            scrollbar_button_color=C["border"],
            scrollbar_button_hover_color=C["accent_purple"])
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure((0, 2), weight=1)
        scroll.grid_columnconfigure(1, minsize=FORM_WIDTH)

        form = ctk.CTkFrame(scroll, fg_color="transparent")
        form.grid(row=0, column=1, sticky="ew", padx=24, pady=30)
        form.grid_columnconfigure(0, weight=1)

        back_button(form, self.on_back_landing).grid(
            row=0, column=0, sticky="w", pady=(0, 26))

        ctk.CTkLabel(form, text="Buat Akun Petugas",
                     font=ctk.CTkFont(family=FONT, size=30, weight="bold"),
                     text_color=C["text_primary"]).grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(form, text="Lengkapi semua field di bawah ini",
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=C["text_muted"]).grid(
            row=2, column=0, sticky="w", pady=(2, 20))

        self.error_lbl = Banner(form)
        self.error_lbl.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        self.error_lbl.hide()

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.grid(row=4, column=0, sticky="ew")

        w, self.e_nama = make_field(fields, "Nama Lengkap *", "Contoh: Nafi Munajib")
        w.pack(fill="x", pady=(0, 12))
        w, self.e_user = make_field(fields, "Username *", "Contoh: nafimunajib")
        w.pack(fill="x", pady=(0, 12))
        w, self.e_email = make_field(fields, "Email (Opsional)",
                                     "Contoh: nafi@polines.ac.id")
        w.pack(fill="x", pady=(0, 12))

        pass_row = ctk.CTkFrame(fields, fg_color="transparent")
        pass_row.pack(fill="x")
        pass_row.grid_columnconfigure((0, 1), weight=1)

        w1, self.e_pass = make_field(pass_row, "Password *", "Buat password",
                                     is_pass=True)
        w1.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        w2, self.e_konfirm = make_field(pass_row, "Konfirmasi Password *",
                                        "Ulangi password", is_pass=True)
        w2.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        make_button(fields, "Buat Akun Sekarang →", self._proses_register).pack(
            fill="x", pady=(22, 16))

        link_f = ctk.CTkFrame(fields, fg_color="transparent")
        link_f.pack()
        ctk.CTkLabel(link_f, text="Sudah punya akun?",
                     font=ctk.CTkFont(family=FONT, size=13),
                     text_color=C["text_muted"]).pack(side="left")
        ctk.CTkButton(
            link_f, text=" Masuk di sini", width=110, height=28,
            fg_color="transparent", text_color=C["accent_purple"],
            hover_color=C["card_soft"],
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            command=self.on_go_login).pack(side="left")

    def _proses_register(self):
        pw = self.e_pass.get().strip()
        kf = self.e_konfirm.get().strip()
        if pw != kf:
            self.error_lbl.show("⚠️  Konfirmasi password tidak cocok!")
            return
        sukses, pesan = register_user(
            self.e_nama.get().strip(),
            self.e_user.get().strip(),
            self.e_email.get().strip(),
            pw)
        if sukses:
            self.error_lbl.hide()
            messagebox.showinfo("Registrasi Berhasil ✅", pesan)
            self.on_go_login()
        else:
            self.error_lbl.show(f"⚠️  {pesan}")