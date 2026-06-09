import flet as ft
import asyncio
import sqlite3
import hashlib
import os

DB_PATH = "users_stressguard.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username: str, password: str) -> tuple[bool, str]:
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username.strip(), hash_password(password))
        )
        conn.commit()
        conn.close()
        return True, "Berhasil didaftarkan!"
    except sqlite3.IntegrityError:
        return False, "Username sudah digunakan!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def login_user(username: str, password: str) -> tuple[bool, str]:
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username FROM users WHERE username = ? AND password = ?",
            (username.strip(), hash_password(password))
        )
        user = cursor.fetchone()
        conn.close()
        if user:
            return True, user[1] 
        else:
            return False, "Username atau password salah!"
    except Exception as e:
        return False, f"Error: {str(e)}"

init_db()


def main(page: ft.Page):
    page.title = "Plant Stress Guard"
    page.theme_mode = ft.ThemeMode.LIGHT

    STATUS_CONFIG = {
        "Stress Berat": {
            "icon": ft.Icons.WARNING_ROUNDED,
            "color": "#D32F2F",
            "bg": "#FFEBEE",
            "bg2": "#FFCDD2",
            "desc": "Suhu sangat tinggi & tanah sangat kering.\nSegera siram dan naungi tanaman!",
            "saran": [
                "💧 Siram tanaman segera dengan air secukupnya",
                "⛱️ Berikan naungan / paranet untuk mengurangi paparan sinar matahari",
                "🌬️ Pastikan sirkulasi udara di sekitar tanaman cukup baik",
                "📋 Pantau kondisi setiap 2–3 jam sekali",
            ],
        },
        "Stress Sedang": {
            "icon": ft.Icons.THERMOSTAT,
            "color": "#F57C00",
            "bg": "#FFF3E0",
            "bg2": "#FFE0B2",
            "desc": "Suhu tinggi namun kelembapan masih cukup.\nPantau terus dan tambah frekuensi siram.",
            "saran": [
                "🌡️ Pantau suhu secara berkala, hindari panas puncak (10.00–14.00)",
                "💧 Tambah frekuensi penyiraman 1–2 kali sehari",
                "🌿 Periksa daun apakah ada tanda layu atau menguning",
                "📋 Catat perkembangan kondisi tanaman setiap hari",
            ],
        },
        "Stress Ringan": {
            "icon": ft.Icons.WATER_DROP_OUTLINED,
            "color": "#1976D2",
            "bg": "#E3F2FD",
            "bg2": "#BBDEFB",
            "desc": "Suhu aman namun tanah mulai kering.\nSiram secara rutin untuk menjaga kelembapan.",
            "saran": [
                "💧 Siram tanaman secara rutin pagi dan sore",
                "🌱 Tambahkan mulsa di sekitar tanaman untuk menjaga kelembapan tanah",
                "📊 Pantau kelembapan tanah setiap hari",
                "✅ Kondisi masih dapat dikendalikan dengan perawatan rutin",
            ],
        },
        "Sehat": {
            "icon": ft.Icons.ECO_ROUNDED,
            "color": "#388E3C",
            "bg": "#E8F5E9",
            "bg2": "#C8E6C9",
            "desc": "Kondisi suhu & kelembapan ideal.\nTanaman dalam keadaan sehat. Pertahankan!",
            "saran": [
                "✅ Pertahankan jadwal penyiraman yang sudah berjalan",
                "🌿 Lakukan pemupukan sesuai jadwal untuk mendukung pertumbuhan",
                "👁️ Tetap pantau kondisi tanaman secara berkala",
                "📈 Kondisi optimal — tanaman tumbuh dengan baik!",
            ],
        },
    }

    def classify(suhu: float, kelembapan: float) -> str:
        if suhu > 32:
            return "Stress Berat" if kelembapan < 40 else "Stress Sedang"
        else:
            return "Stress Ringan" if kelembapan < 50 else "Sehat"

    def build_splash_view():
        return ft.View(
            controls=[
                ft.Container(
                    expand=True,
                    image=ft.DecorationImage(
                        src="background_1.png", fit=ft.BoxFit.COVER
                    ),
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                        controls=[
                            ft.Container(expand=True),
                            ft.Container(
                                padding=ft.Padding(0, 0, 0, 80),
                                content=ft.GestureDetector(
                                    on_tap=lambda _: navigate_to("login"),
                                    content=ft.Container(
                                        width=220,
                                        height=60,
                                        border_radius=30,
                                        bgcolor=ft.Colors.WHITE,
                                        shadow=ft.BoxShadow(
                                            blur_radius=15,
                                            color=ft.Colors.with_opacity(
                                                0.3, ft.Colors.BLACK
                                            ),
                                            offset=ft.Offset(0, 4),
                                        ),
                                        alignment=ft.Alignment(0, 0),
                                        content=ft.Text(
                                            "Let's Go!",
                                            size=24,
                                            weight=ft.FontWeight.W_900,
                                            style=ft.TextStyle(letter_spacing=3),
                                        ),
                                    ),
                                ),
                            ),
                        ],
                    ),
                )
            ],
            route="/",
            padding=0,
        )

    def build_login_view():
        txt_username = ft.TextField(
            label="Username",
            width=300,
            prefix_icon=ft.Icons.PERSON,
            border_radius=12,
        )
        txt_password = ft.TextField(
            label="Password",
            password=True,
            can_reveal_password=True,
            width=300,
            prefix_icon=ft.Icons.LOCK,
            border_radius=12,
        )
        lbl_error = ft.Text(value="", color=ft.Colors.RED_400)

        def login_clicked(e):
            if not txt_username.value or not txt_password.value:
                lbl_error.value = "Isi username dan password!"
                page.update()
                return

            sukses, pesan = login_user(txt_username.value, txt_password.value)
            if sukses:
                lbl_error.value = ""
                navigate_to("dashboard")
            else:
                lbl_error.value = pesan
                page.update()

        return ft.View(
            controls=[
                ft.Container(
                    expand=True,
                    image=ft.DecorationImage(
                        src="background_2.png", fit=ft.BoxFit.COVER
                    ),
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                        controls=[
                            ft.Container(height=20),
                            ft.Container(
                                width=340,
                                padding=ft.Padding(30, 30, 30, 30),
                                border_radius=20,
                                bgcolor=ft.Colors.WHITE,
                                shadow=ft.BoxShadow(
                                    blur_radius=20,
                                    color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK),
                                    offset=ft.Offset(0, 5),
                                ),
                                content=ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=16,
                                    controls=[
                                        txt_username,
                                        txt_password,
                                        lbl_error,
                                        ft.GestureDetector(
                                            on_tap=login_clicked,
                                            content=ft.Container(
                                                width=300,
                                                height=50,
                                                border_radius=12,
                                                bgcolor="#4CAF50",
                                                alignment=ft.Alignment(0, 0),
                                                content=ft.Text(
                                                    "MASUK",
                                                    color=ft.Colors.WHITE,
                                                    size=16,
                                                    weight=ft.FontWeight.BOLD,
                                                    style=ft.TextStyle(
                                                        letter_spacing=2
                                                    ),
                                                ),
                                            ),
                                        ),
                                        ft.TextButton(
                                            "Belum punya akun? Daftar",
                                            on_click=lambda _: navigate_to("register"),
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                )
            ],
            route="/login",
            padding=0,
        )

    def build_register_view():
        txt_username = ft.TextField(
            label="Buat Username",
            width=300,
            prefix_icon=ft.Icons.PERSON_ADD,
            border_radius=12,
        )
        txt_password = ft.TextField(
            label="Buat Password",
            password=True,
            width=300,
            prefix_icon=ft.Icons.PASSWORD,
            border_radius=12,
        )
        lbl_status = ft.Text(value="", color=ft.Colors.RED_400)

        async def register_clicked(e):
            if not txt_username.value or not txt_password.value:
                lbl_status.value = "Isi dulu datanya!"
                lbl_status.color = ft.Colors.RED_400
                page.update()
                return

            sukses, pesan = register_user(txt_username.value, txt_password.value)
            if sukses:
                lbl_status.value = "Berhasil! Kembali ke login..."
                lbl_status.color = "#4CAF50"
                page.update()
                await asyncio.sleep(1)
                navigate_to("login")
            else:
                lbl_status.value = pesan
                lbl_status.color = ft.Colors.RED_400
                page.update()

        return ft.View(
            controls=[
                ft.Container(
                    expand=True,
                    image=ft.DecorationImage(
                        src="background_2.png", fit=ft.BoxFit.COVER
                    ),
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                        controls=[
                            ft.Text("DAFTAR AKUN", size=28, weight=ft.FontWeight.W_900),
                            ft.Container(height=20),
                            ft.Container(
                                width=340,
                                padding=ft.Padding(30, 30, 30, 30),
                                border_radius=20,
                                bgcolor=ft.Colors.WHITE,
                                shadow=ft.BoxShadow(
                                    blur_radius=20,
                                    color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK),
                                    offset=ft.Offset(0, 5),
                                ),
                                content=ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=16,
                                    controls=[
                                        txt_username,
                                        txt_password,
                                        lbl_status,
                                        ft.GestureDetector(
                                            on_tap=register_clicked,
                                            content=ft.Container(
                                                width=300,
                                                height=50,
                                                border_radius=12,
                                                bgcolor="#4CAF50",
                                                alignment=ft.Alignment(0, 0),
                                                content=ft.Text(
                                                    "DAFTAR SEKARANG",
                                                    color=ft.Colors.WHITE,
                                                    size=15,
                                                    weight=ft.FontWeight.BOLD,
                                                    style=ft.TextStyle(
                                                        letter_spacing=1
                                                    ),
                                                ),
                                            ),
                                        ),
                                        ft.TextButton(
                                            "Kembali ke Login",
                                            on_click=lambda _: navigate_to("login"),
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                )
            ],
            route="/register",
            appbar=ft.AppBar(
                title=ft.Text(
                    "Daftar Akun Baru", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD
                ),
                bgcolor="#4CAF50",
                automatically_imply_leading=False,
                leading=ft.IconButton(
                    ft.Icons.ARROW_BACK,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda _: navigate_back(),
                ),
            ),
            padding=0,
        )

    def build_dashboard_view():

        txt_tanaman = ft.TextField(
            label="Jenis / Nama Tanaman",
            hint_text="Contoh: Padi, Jagung, Tomat",
            width=280,
            prefix_icon=ft.Icons.GRASS,
            border_radius=14,
            border_color="#4CAF50",
            focused_border_color="#2E7D32",
            capitalization=ft.TextCapitalization.WORDS,
        )
        txt_suhu = ft.TextField(
            label="Suhu (°C)",
            hint_text="Contoh: 35",
            width=280,
            keyboard_type=ft.KeyboardType.NUMBER,
            prefix_icon=ft.Icons.DEVICE_THERMOSTAT,
            border_radius=14,
            border_color="#4CAF50",
            focused_border_color="#2E7D32",
        )
        txt_kelembapan = ft.TextField(
            label="Kelembapan Tanah (%)",
            hint_text="Contoh: 45",
            width=280,
            keyboard_type=ft.KeyboardType.NUMBER,
            prefix_icon=ft.Icons.WATER_DROP,
            border_radius=14,
            border_color="#4CAF50",
            focused_border_color="#2E7D32",
        )
        lbl_error = ft.Text(value="", color=ft.Colors.RED_400, size=13)

        def check_stress(e):
            lbl_error.value = ""
            raw_suhu = txt_suhu.value.strip().replace(",", ".")
            raw_hum = txt_kelembapan.value.strip().replace(",", ".")
            nama_tanaman = txt_tanaman.value.strip()

            if not nama_tanaman:
                lbl_error.value = "Masukkan jenis / nama tanaman terlebih dahulu."
                page.update()
                return
            if not raw_suhu or not raw_hum:
                lbl_error.value = "Masukkan nilai suhu dan kelembapan terlebih dahulu."
                page.update()
                return
            try:
                suhu = float(raw_suhu)
                hum = float(raw_hum)
            except ValueError:
                lbl_error.value = (
                    "Nilai suhu & kelembapan harus berupa angka (contoh: 33.5)."
                )
                page.update()
                return
            if not (0 <= suhu <= 80):
                lbl_error.value = "Suhu harus antara 0 – 80 °C."
                page.update()
                return
            if not (0 <= hum <= 100):
                lbl_error.value = "Kelembapan harus antara 0 – 100 %."
                page.update()
                return

            navigate_to(
                "result",
                data={
                    "tanaman": nama_tanaman,
                    "suhu": suhu,
                    "kelembapan": hum,
                    "status": classify(suhu, hum),
                },
            )

        def reset_form(e):
            txt_tanaman.value = ""
            txt_suhu.value = ""
            txt_kelembapan.value = ""
            lbl_error.value = ""
            page.update()

        btn_cek = ft.GestureDetector(
            on_tap=check_stress,
            content=ft.Container(
                width=280,
                height=52,
                border_radius=14,
                bgcolor="#4CAF50",
                shadow=ft.BoxShadow(
                    blur_radius=10,
                    color=ft.Colors.with_opacity(0.25, ft.Colors.GREEN),
                    offset=ft.Offset(0, 4),
                ),
                alignment=ft.Alignment(0, 0),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(
                            ft.Icons.SEARCH_ROUNDED, color=ft.Colors.WHITE, size=20
                        ),
                        ft.Text(
                            "CEK KONDISI TANAMAN",
                            color=ft.Colors.WHITE,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            style=ft.TextStyle(letter_spacing=1),
                        ),
                    ],
                ),
            ),
        )

        btn_reset = ft.TextButton(
            content=ft.Row(
                spacing=4,
                tight=True,
                controls=[
                    ft.Icon(ft.Icons.REFRESH_ROUNDED, size=16, color="#888888"),
                    ft.Text("Reset", color="#888888", size=13),
                ],
            ),
            on_click=reset_form,
        )

        return ft.View(
            route="/dashboard",
            padding=0,
            appbar=ft.AppBar(
                title=ft.Text(
                    "Dashboard", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD
                ),
                bgcolor="#4CAF50",
                automatically_imply_leading=False,
                actions=[
                    ft.IconButton(
                        ft.Icons.LOGOUT_ROUNDED,
                        icon_color=ft.Colors.WHITE,
                        tooltip="Keluar",
                        on_click=lambda _: navigate_to("login"),
                    )
                ],
            ),
            controls=[
                ft.Container(
                    expand=True,
                    image=ft.DecorationImage(
                        src="background_3.png", fit=ft.BoxFit.COVER
                    ),
                    content=ft.Column(
                        expand=True,
                        alignment=ft.MainAxisAlignment.START,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=18,
                        controls=[
                            ft.Container(height=160),
                            ft.Container(
                                width=320,
                                padding=ft.Padding(24, 22, 24, 22),
                                border_radius=20,
                                bgcolor=ft.Colors.WHITE,
                                shadow=ft.BoxShadow(
                                    blur_radius=16,
                                    color=ft.Colors.with_opacity(0.09, ft.Colors.BLACK),
                                    offset=ft.Offset(0, 4),
                                ),
                                content=ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=16,
                                    controls=[
                                        txt_tanaman,
                                        txt_suhu,
                                        txt_kelembapan,
                                        lbl_error,
                                        btn_cek,
                                        btn_reset,
                                    ],
                                ),
                            ),
                        ],
                    ),
                ),
            ],
        )

    def build_result_view(data: dict):
        status = data["status"]
        cfg = STATUS_CONFIG[status]
        tanaman = data["tanaman"]
        suhu = data["suhu"]
        kelembapan = data["kelembapan"]

        def make_chip(label: str, value: str) -> ft.Container:
            return ft.Container(
                padding=ft.Padding(12, 8, 12, 8),
                border_radius=20,
                bgcolor=ft.Colors.with_opacity(0.18, cfg["color"]),
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                    controls=[
                        ft.Text(
                            label,
                            size=10,
                            color=cfg["color"],
                            weight=ft.FontWeight.W_600,
                        ),
                        ft.Text(
                            value,
                            size=14,
                            color=cfg["color"],
                            weight=ft.FontWeight.W_800,
                        ),
                    ],
                ),
            )

        status_banner = ft.Container(
            width=float("inf"),
            padding=ft.Padding(24, 32, 24, 32),
            bgcolor=cfg["bg2"],
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(cfg["icon"], size=64, color=cfg["color"]),
                    ft.Text(
                        status,
                        size=28,
                        weight=ft.FontWeight.W_900,
                        color=cfg["color"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        f"🌿 {tanaman}",
                        size=14,
                        color=cfg["color"],
                        italic=True,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

        chips_row = ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
            controls=[
                make_chip("🌡 Suhu", f"{suhu} °C"),
                make_chip("💧 Kelembapan", f"{kelembapan} %"),
            ],
        )

        desc_card = ft.Container(
            width=320,
            padding=ft.Padding(18, 16, 18, 16),
            border_radius=16,
            bgcolor=cfg["bg"],
            border=ft.Border(
                left=ft.BorderSide(4, cfg["color"]),
                top=ft.BorderSide(0),
                right=ft.BorderSide(0),
                bottom=ft.BorderSide(0),
            ),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Text(
                        "Kondisi Tanaman",
                        size=13,
                        weight=ft.FontWeight.W_700,
                        color=cfg["color"],
                    ),
                    ft.Text(cfg["desc"], size=13, color="#444444"),
                ],
            ),
        )

        saran_items = [
            ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Text(saran, size=13, color="#333333", expand=True),
                ],
            )
            for saran in cfg["saran"]
        ]

        saran_card = ft.Container(
            width=320,
            padding=ft.Padding(18, 16, 18, 16),
            border_radius=16,
            bgcolor=ft.Colors.WHITE,
            shadow=ft.BoxShadow(
                blur_radius=12,
                color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(
                                ft.Icons.TIPS_AND_UPDATES_ROUNDED,
                                color=cfg["color"],
                                size=18,
                            ),
                            ft.Text(
                                "Rekomendasi Tindakan",
                                size=13,
                                weight=ft.FontWeight.W_700,
                                color=cfg["color"],
                            ),
                        ],
                    ),
                    ft.Divider(
                        height=1, color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK)
                    ),
                    *saran_items,
                ],
            ),
        )

        btn_cek_lagi = ft.GestureDetector(
            on_tap=lambda _: navigate_back(),
            content=ft.Container(
                width=280,
                height=52,
                border_radius=14,
                bgcolor="#4CAF50",
                shadow=ft.BoxShadow(
                    blur_radius=10,
                    color=ft.Colors.with_opacity(0.25, ft.Colors.GREEN),
                    offset=ft.Offset(0, 4),
                ),
                alignment=ft.Alignment(0, 0),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(
                            ft.Icons.ARROW_BACK_ROUNDED, color=ft.Colors.WHITE, size=20
                        ),
                        ft.Text(
                            "CEK TANAMAN LAIN",
                            color=ft.Colors.WHITE,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            style=ft.TextStyle(letter_spacing=1),
                        ),
                    ],
                ),
            ),
        )

        return ft.View(
            route="/result",
            padding=0,
            appbar=ft.AppBar(
                title=ft.Text(
                    "Hasil Pengecekan", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD
                ),
                bgcolor=cfg["color"],
                automatically_imply_leading=False,
                leading=ft.IconButton(
                    ft.Icons.ARROW_BACK,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda _: navigate_back(),
                ),
            ),
            controls=[
                ft.Container(
                    expand=True,
                    image=ft.DecorationImage(
                        src="background_3.png", fit=ft.BoxFit.COVER
                    ),
                    content=ft.Column(
                        expand=True,
                        alignment=ft.MainAxisAlignment.START,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=0,
                        controls=[
                            status_banner,
                            ft.Container(height=20),
                            chips_row,
                            ft.Container(height=16),
                            desc_card,
                            ft.Container(height=12),
                            saran_card,
                            ft.Container(height=24),
                            btn_cek_lagi,
                            ft.Container(height=32),
                        ],
                    ),
                )
            ],
        )

    def navigate_to(screen: str, data: dict = None):
        if screen == "splash":
            page.views.clear()
            page.views.append(build_splash_view())
        elif screen == "login":
            page.views.clear()
            page.views.append(build_splash_view())
            page.views.append(build_login_view())
        elif screen == "register":
            page.views.append(build_register_view())
        elif screen == "dashboard":
            page.views.clear()
            page.views.append(build_dashboard_view())
        elif screen == "result" and data:
            page.views.append(build_result_view(data))
        page.update()

    def navigate_back():
        if len(page.views) > 1:
            page.views.pop()
            page.update()

    page.on_view_pop = lambda e: navigate_back()

    page.views.append(build_splash_view())
    page.update()


ft.run(main)
