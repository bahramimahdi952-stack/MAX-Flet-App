
import asyncio
import json
import random
import urllib.error
import urllib.parse
import urllib.request

import flet as ft


# ---------------- CONFIG ----------------

APP_TITLE = "MAX SMS"
SERVER_URL = "http://192.168.1.100:8000"

# همان کلید API نسخه ویندوز
API_KEY = "MaxSMS_2026_MySecretKey_987654"

BLUE = "#2463EB"
HOVER_BLUE = "#1749B5"
BG = "#F1F5F9"
TEXT = "#111827"
MUTED = "#64748B"
WHITE = "#FFFFFF"
RED = "#C62828"


class MaxSMS:
    def __init__(self, page: ft.Page):
        self.page = page
        self.user_id = None
        self.user_name = ""
        self.contacts = []
        self.active_contact = None
        self.chat_messages = None
        self.message_input = None
        self.delete_confirm = False

        self.page.title = APP_TITLE
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.rtl = True

        self.show_start()

    # ---------------- API ----------------

    async def request(self, method, path, payload=None):
        def do_request():
            url = SERVER_URL.rstrip("/") + path

            data = None
            if payload is not None:
                data = json.dumps(payload).encode("utf-8")

            headers = {
                "X-API-Key": API_KEY,
                "Accept": "application/json",
            }

            if data is not None:
                headers["Content-Type"] = "application/json"

            req = urllib.request.Request(
                url,
                data=data,
                headers=headers,
                method=method,
            )

            with urllib.request.urlopen(req, timeout=12) as response:
                raw = response.read().decode("utf-8")
                return json.loads(raw) if raw else None

        return await asyncio.to_thread(do_request)

    def error_text(self, error):
        if isinstance(error, urllib.error.HTTPError):
            try:
                detail = error.read().decode("utf-8", "ignore")
            except Exception:
                detail = str(error)

            return f"خطای سرور {error.code}: {detail[:250]}"

        if isinstance(error, urllib.error.URLError):
            return "اتصال به سرور برقرار نشد. وای‌فای و روشن بودن سرور را بررسی کن."

        return str(error)

    def snack(self, message):
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(message)
        )
        self.page.snack_bar.open = True
        self.page.update()

    # ---------------- UI HELPERS ----------------

    def header(self, title, subtitle=None, back=None):
        controls = []

        if back is not None:
            controls.append(
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    icon_color=WHITE,
                    on_click=back,
                )
            )

        title_controls = [
            ft.Text(
                title,
                size=21,
                weight=ft.FontWeight.BOLD,
                color=WHITE,
            )
        ]

        if subtitle:
            title_controls.append(
                ft.Text(
                    subtitle,
                    size=12,
                    color="#DCE8FF",
                )
            )

        controls.append(
            ft.Column(
                title_controls,
                spacing=2,
                expand=True,
            )
        )

        return ft.Container(
            bgcolor=BLUE,
            padding=ft.Padding.symmetric(horizontal=12, vertical=13),
            content=ft.Row(
                controls,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def action_button(self, title, icon, callback, color=BLUE):
        return ft.Button(
            title,
            icon=icon,
            bgcolor=color,
            color=WHITE,
            height=48,
            on_click=callback,
        )

    def show_page(self, content):
        self.page.controls.clear()
        self.page.add(content)
        self.page.update()

    # ---------------- START ----------------

    def show_start(self):
        self.user_id = None
        self.active_contact = None

        self.show_page(
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                padding=24,
                content=ft.Column(
                    [
                        ft.Container(
                            width=82,
                            height=82,
                            bgcolor=BLUE,
                            border_radius=24,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.FORUM_ROUNDED,
                                color=WHITE,
                                size=43,
                            ),
                        ),
                        ft.Text(
                            "MAX SMS",
                            size=32,
                            weight=ft.FontWeight.BOLD,
                            color=BLUE,
                        ),
                        ft.Text(
                            "پیام‌رسان محلی شما",
                            color=MUTED,
                            size=14,
                        ),
                        ft.Container(height=25),
                        self.action_button(
                            "Login",
                            ft.Icons.LOGIN,
                            lambda e: self.show_login(),
                        ),
                        self.action_button(
                            "Sign Up",
                            ft.Icons.PERSON_ADD,
                            lambda e: self.show_signup(),
                            color="#16803C",
                        ),
                        ft.Container(height=12),
                        ft.Text(
                            "MAX SMS | Ma3di_X",
                            color=MUTED,
                            size=11,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=13,
                    width=360,
                ),
            )
        )

    # ---------------- LOGIN ----------------

    def show_login(self):
        name_field = ft.TextField(
            label="Name",
            hint_text="نام حساب کاربری",
            border_radius=12,
        )

        password_field = ft.TextField(
            label="Password",
            password=True,
            can_reveal_password=True,
            border_radius=12,
        )

        id_field = ft.TextField(
            label="Id",
            hint_text="شناسه حساب کاربری",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=12,
        )

        status = ft.Text("", color=MUTED, size=12)

        async def do_login(e):
            name = (name_field.value or "").strip()
            password = (password_field.value or "").strip()
            raw_id = (id_field.value or "").strip()

            if not name or not password or not raw_id:
                status.value = "تمام فیلدها را تکمیل کن."
                self.page.update()
                return

            try:
                uid = int(raw_id)
                if uid <= 0:
                    raise ValueError()
            except ValueError:
                status.value = "شناسه کاربری معتبر نیست."
                self.page.update()
                return

            login_button.disabled = True
            status.value = "در حال بررسی اطلاعات حساب..."
            self.page.update()

            try:
                await self.request(
                    "POST",
                    "/auth/login",
                    {
                        "user_id": uid,
                        "name": name,
                        "password": password,
                    },
                )

                self.user_id = uid
                self.user_name = name

                await self.load_home()

            except Exception as ex:
                status.value = self.error_text(ex)
                login_button.disabled = False
                self.page.update()

        login_button = self.action_button(
            "ورود به حساب",
            ft.Icons.LOGIN,
            do_login,
        )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "Login",
                        "ورود به حساب MAX SMS",
                        lambda e: self.show_start(),
                    ),
                    ft.Container(
                        expand=True,
                        padding=22,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Column(
                            [
                                ft.Text(
                                    "ورود به حساب کاربری",
                                    size=22,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT,
                                ),
                                name_field,
                                password_field,
                                id_field,
                                login_button,
                                status,
                                ft.TextButton(
                                    "حساب نداری؟ ثبت‌نام کن",
                                    on_click=lambda e: self.show_signup(),
                                ),
                            ],
                            spacing=16,
                            width=380,
                            alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    # ---------------- SIGN UP ----------------

    def show_signup(self):
        generated_id = random.randint(111111, 999999)

        name_field = ft.TextField(
            label="Name",
            border_radius=12,
        )

        list_name_field = ft.TextField(
            label="List_Name",
            border_radius=12,
        )

        password_field = ft.TextField(
            label="Password",
            password=True,
            can_reveal_password=True,
            border_radius=12,
        )

        id_field = ft.TextField(
            label="Id (شناسه خودکار)",
            value=str(generated_id),
            disabled=True,
            border_radius=12,
        )

        status = ft.Text("", color=MUTED, size=12)

        async def do_register(e):
            name = (name_field.value or "").strip()
            list_name = (list_name_field.value or "").strip()
            password = (password_field.value or "").strip()

            if not name or not list_name or not password:
                status.value = "نام، نام نمایشی و رمز عبور را وارد کن."
                self.page.update()
                return

            register_button.disabled = True
            status.value = "در حال ساخت حساب..."
            self.page.update()

            try:
                await self.request(
                    "POST",
                    "/auth/register",
                    {
                        "user_id": generated_id,
                        "name": name,
                        "list_name": list_name,
                        "password": password,
                    },
                )

                self.user_id = generated_id
                self.user_name = name

                self.snack(
                    f"حساب ساخته شد. شناسه شما: {generated_id}"
                )

                await self.load_home()

            except Exception as ex:
                status.value = self.error_text(ex)
                register_button.disabled = False
                self.page.update()

        register_button = self.action_button(
            "ساخت حساب",
            ft.Icons.PERSON_ADD,
            do_register,
            color="#16803C",
        )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "Sign Up",
                        "ساخت حساب جدید",
                        lambda e: self.show_start(),
                    ),
                    ft.Container(
                        expand=True,
                        padding=22,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Column(
                            [
                                ft.Text(
                                    "ثبت‌نام در MAX SMS",
                                    size=22,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT,
                                ),
                                name_field,
                                list_name_field,
                                password_field,
                                id_field,
                                register_button,
                                status,
                                ft.Text(
                                    "شناسه به‌صورت خودکار ساخته شده است.",
                                    size=11,
                                    color=MUTED,
                                ),
                            ],
                            spacing=13,
                            width=380,
                            alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    # ---------------- HOME ----------------

    async def load_home(self):
        self.contacts = await self.request(
            "GET",
            f"/contacts/{self.user_id}",
        )
        self.show_home()

    def show_home(self):
        search = ft.TextField(
            hint_text="جست‌وجوی مخاطب...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=13,
            on_change=lambda e: self.filter_contacts(e.control.value),
        )

        self.search_field = search

        self.contact_list = ft.Column(
            spacing=8,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "MAX SMS",
                        f"{self.user_name} | شناسه: {self.user_id}",
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            [
                                search,
                                ft.Text(
                                    "گفت‌وگوها و مخاطبین",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT,
                                ),
                                self.contact_list,
                            ],
                            spacing=12,
                            expand=True,
                        ),
                    ),
                    self.home_menu(),
                ],
                spacing=0,
                expand=True,
            )
        )

        self.filter_contacts("")

    def home_menu(self):
        buttons = [
            (
                "صندوق پیام‌ها",
                ft.Icons.MAIL_OUTLINE,
                self.show_inbox,
            ),
            (
                "مخاطبین من",
                ft.Icons.CONTACTS,
                self.show_contacts,
            ),
            (
                "جست‌وجوی کاربران",
                ft.Icons.SEARCH,
                self.show_user_search,
            ),
            (
                "اطلاعات حساب",
                ft.Icons.INFO_OUTLINE,
                self.show_information,
            ),
            (
                "خروج از حساب",
                ft.Icons.LOGOUT,
                self.logout,
            ),
        ]

        return ft.Container(
            bgcolor=WHITE,
            padding=8,
            content=ft.Row(
                [
                    ft.Container(
                        expand=True,
                        content=ft.Column(
                            [
                                ft.Icon(icon, color=BLUE, size=21),
                                ft.Text(
                                    title,
                                    size=9,
                                    color=TEXT,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                            spacing=3,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        on_click=callback,
                    )
                    for title, icon, callback in buttons
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def filter_contacts(self, query):
        if not hasattr(self, "contact_list"):
            return

        self.contact_list.controls.clear()
        q = (query or "").strip().casefold()

        filtered = [
            c for c in (self.contacts or [])
            if q in str(c.get("name", "")).casefold()
            or q in str(c.get("user_id", ""))
        ]

        for contact in filtered:
            cid = int(contact["user_id"])
            name = str(contact.get("name") or cid)

            self.contact_list.controls.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=14,
                    padding=12,
                    on_click=lambda e, uid=cid, uname=name: self.open_chat(
                        uid,
                        uname,
                    ),
                    content=ft.Row(
                        [
                            ft.Container(
                                width=45,
                                height=45,
                                bgcolor="#DBEAFE",
                                border_radius=23,
                                alignment=ft.Alignment.CENTER,
                                content=ft.Text(
                                    name[:1].upper(),
                                    color=BLUE,
                                    size=19,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                            ft.Column(
                                [
                                    ft.Text(
                                        name,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        f"شناسه: {cid}",
                                        color=MUTED,
                                        size=11,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.Icon(
                                ft.Icons.CHEVRON_LEFT,
                                color=MUTED,
                            ),
                        ]
                    ),
                )
            )

        if not filtered:
            self.contact_list.controls.append(
                ft.Container(
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "مخاطبی پیدا نشد.",
                        color=MUTED,
                    ),
                )
            )

        self.page.update()

    # ---------------- CONTACTS ----------------

    async def refresh_contacts(self):
        try:
            self.contacts = await self.request(
                "GET",
                f"/contacts/{self.user_id}",
            )

            if hasattr(self, "search_field"):
                self.filter_contacts(self.search_field.value)

            self.snack("مخاطبین بروزرسانی شدند.")

        except Exception as ex:
            self.snack(self.error_text(ex))

    async def show_contacts(self, e=None):
        try:
            contacts = await self.request(
                "GET",
                f"/contacts/{self.user_id}",
            )

            self.contacts = contacts

        except Exception as ex:
            self.snack(self.error_text(ex))
            return

        items = []

        for contact in contacts:
            cid = int(contact["user_id"])
            name = str(contact.get("name") or cid)

            items.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    on_click=lambda e, uid=cid, uname=name: self.open_chat(
                        uid,
                        uname,
                    ),
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.PERSON,
                                color=BLUE,
                                size=28,
                            ),
                            ft.Column(
                                [
                                    ft.Text(
                                        name,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        str(cid),
                                        color=MUTED,
                                        size=11,
                                    ),
                                ],
                                expand=True,
                                spacing=3,
                            ),
                            ft.Icon(
                                ft.Icons.CHEVRON_LEFT,
                                color=MUTED,
                            ),
                        ]
                    ),
                )
            )

        if not items:
            items.append(
                ft.Text(
                    "هنوز مخاطبی نداری.",
                    color=MUTED,
                )
            )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "My Contacts",
                        "مخاطبین من",
                        lambda e: self.show_home(),
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            items,
                            spacing=9,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    # ---------------- USER SEARCH ----------------

    async def show_user_search(self, e=None):
        try:
            users = await self.request(
                "GET",
                f"/users/search/{self.user_id}",
            )
        except Exception as ex:
            self.snack(self.error_text(ex))
            return

        search_field = ft.TextField(
            hint_text="جست‌وجو با نام یا شناسه...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=12,
        )

        results = ft.Column(
            spacing=8,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        def normalize(value):
            return (
                str(value)
                .strip()
                .casefold()
                .replace("ي", "ی")
                .replace("ك", "ک")
            )

        async def add_contact(uid, uname):
            try:
                await self.request(
                    "POST",
                    f"/contacts/{self.user_id}/{uid}",
                )

                self.snack(f"{uname} به مخاطبین اضافه شد.")
                await self.refresh_contacts()
                await self.show_user_search()

            except Exception as ex:
                self.snack(self.error_text(ex))

        def update_results(e=None):
            query = normalize(search_field.value)
            results.controls.clear()
            matches = []

            for item in users:
                uid = str(item["user_id"])
                uname = str(item["name"])

                nuid = normalize(uid)
                nname = normalize(uname)

                if not query:
                    priority = 1
                elif nname.startswith(query) or nuid.startswith(query):
                    priority = 0
                elif query in nname or query in nuid:
                    priority = 1
                else:
                    continue

                matches.append(
                    (
                        priority,
                        uid,
                        uname,
                        bool(item.get("is_contact")),
                    )
                )

            matches.sort(
                key=lambda x: (x[0], x[2].casefold())
            )

            for priority, uid, uname, already in matches:
                color = (
                    "#777777"
                    if already
                    else "#16803C"
                    if priority == 0
                    else BLUE
                )

                results.controls.append(
                    ft.Container(
                        bgcolor=color,
                        border_radius=12,
                        padding=13,
                        content=ft.Row(
                            [
                                ft.Column(
                                    [
                                        ft.Text(
                                            uname,
                                            color=WHITE,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                        ft.Text(
                                            f"شناسه: {uid}",
                                            color=WHITE,
                                            size=11,
                                        ),
                                    ],
                                    expand=True,
                                    spacing=3,
                                ),
                                ft.Text(
                                    "✓ اضافه شده"
                                    if already
                                    else "افزودن",
                                    color=WHITE,
                                    size=12,
                                ),
                            ]
                        ),
                        on_click=(
                            None
                            if already
                            else lambda e, u=uid, n=uname: add_contact(
                                u,
                                n,
                            )
                        ),
                    )
                )

            if not matches:
                results.controls.append(
                    ft.Text(
                        "کاربری پیدا نشد.",
                        color=MUTED,
                    )
                )

            self.page.update()

        search_field.on_change = update_results

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "Contact Search",
                        "جست‌وجوی کاربران",
                        lambda e: self.show_home(),
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            [
                                search_field,
                                results,
                            ],
                            spacing=12,
                            expand=True,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

        update_results()

    # ---------------- INBOX ----------------

    async def show_inbox(self, e=None):
        try:
            rows = await self.request(
                "GET",
                f"/inbox/{self.user_id}",
            )
        except Exception as ex:
            self.snack(self.error_text(ex))
            return

        items = []

        for last in rows or []:
            cid = int(last["contact_id"])
            name = str(last.get("contact_name") or cid)
            sender = int(last.get("sender_id", 0))

            preview = (
                "You: "
                if sender == self.user_id
                else ""
            ) + str(last.get("message", ""))

            if len(preview) > 65:
                preview = preview[:62] + "..."

            items.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=13,
                    padding=12,
                    on_click=lambda e, uid=cid, uname=name: self.open_chat(
                        uid,
                        uname,
                    ),
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(
                                        name,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                        expand=True,
                                    ),
                                    ft.Text(
                                        str(cid),
                                        color=MUTED,
                                        size=11,
                                    ),
                                ]
                            ),
                            ft.Text(
                                preview,
                                color=MUTED,
                                size=12,
                                max_lines=2,
                            ),
                            ft.Text(
                                str(last.get("sent_at", "")),
                                color=MUTED,
                                size=10,
                            ),
                        ],
                        spacing=5,
                    ),
                )
            )

        if not items:
            items.append(
                ft.Container(
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "هنوز هیچ گفت‌وگویی نداری.",
                        color=MUTED,
                    ),
                )
            )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "Inbox",
                        "صندوق پیام‌ها",
                        lambda e: self.show_home(),
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            items,
                            spacing=9,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    # ---------------- CHAT ----------------

    async def open_chat(self, contact_id, contact_name):
        self.active_contact = (contact_id, contact_name)
        self.show_chat_shell()
        await self.load_messages()

    def show_chat_shell(self):
        cid, name = self.active_contact

        self.chat_messages = ft.Column(
            spacing=9,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )

        self.message_input = ft.TextField(
            hint_text="پیامت را بنویس...",
            expand=True,
            border_radius=18,
            min_lines=1,
            max_lines=4,
            on_submit=self.send_message,
        )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        name,
                        f"شناسه: {cid}",
                        lambda e: self.show_home(),
                    ),
                    ft.Container(
                        expand=True,
                        padding=12,
                        content=self.chat_messages,
                    ),
                    ft.Container(
                        bgcolor=WHITE,
                        padding=9,
                        content=ft.Row(
                            [
                                self.message_input,
                                ft.IconButton(
                                    icon=ft.Icons.SEND_ROUNDED,
                                    icon_color=WHITE,
                                    bgcolor=BLUE,
                                    on_click=self.send_message,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.REFRESH,
                                    icon_color=BLUE,
                                    on_click=self.load_messages,
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.END,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    async def load_messages(self, e=None):
        if not self.active_contact:
            return

        cid, _name = self.active_contact

        try:
            messages = await self.request(
                "GET",
                f"/messages/{self.user_id}/{cid}",
            )

            self.chat_messages.controls.clear()

            for item in messages or []:
                mine = int(item["sender_id"]) == self.user_id

                bubble = ft.Container(
                    bgcolor=BLUE if mine else WHITE,
                    padding=ft.Padding.symmetric(
                        horizontal=13,
                        vertical=9,
                    ),
                    border_radius=14,
                    content=ft.Column(
                        [
                            ft.Text(
                                item.get("message", ""),
                                color=WHITE if mine else TEXT,
                                size=14,
                                selectable=True,
                            ),
                            ft.Text(
                                str(item.get("sent_at", "")),
                                color="#DCE8FF" if mine else MUTED,
                                size=9,
                                text_align=ft.TextAlign.RIGHT,
                            ),
                        ],
                        spacing=4,
                    ),
                )

                self.chat_messages.controls.append(
                    ft.Row(
                        [bubble],
                        alignment=(
                            ft.MainAxisAlignment.END
                            if mine
                            else ft.MainAxisAlignment.START
                        ),
                    )
                )

            self.page.update()

        except Exception as ex:
            self.snack(self.error_text(ex))

    async def send_message(self, e=None):
        if not self.active_contact:
            return

        message = (self.message_input.value or "").strip()

        if not message:
            return

        cid, _name = self.active_contact

        self.message_input.disabled = True
        self.page.update()

        try:
            await self.request(
                "POST",
                "/messages",
                {
                    "sender_id": self.user_id,
                    "receiver_id": cid,
                    "message": message,
                },
            )

            self.message_input.value = ""
            await self.load_messages()

        except Exception as ex:
            self.snack(self.error_text(ex))

        finally:
            self.message_input.disabled = False
            self.page.update()

    # ---------------- ACCOUNT INFO ----------------

    async def show_information(self, e=None):
        try:
            info = await self.request(
                "GET",
                f"/account/{self.user_id}",
            )
        except Exception as ex:
            self.snack(self.error_text(ex))
            return

        rows = []

        for key, value in info.items():
            if key in ("password", "password_hash"):
                value = "********"

            rows.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=10,
                    padding=12,
                    content=ft.Column(
                        [
                            ft.Text(
                                str(key),
                                color=MUTED,
                                size=11,
                            ),
                            ft.Text(
                                str(value),
                                color=TEXT,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ],
                        spacing=3,
                    ),
                )
            )

        self.show_page(
            ft.Column(
                [
                    self.header(
                        "My Information",
                        "اطلاعات حساب",
                        lambda e: self.show_home(),
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            rows,
                            spacing=8,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

    # ---------------- LOGOUT ----------------

    def logout(self, e=None):
        self.user_id = None
        self.user_name = ""
        self.contacts = []
        self.active_contact = None
        self.show_start()

    # ---------------- DELETE ACCOUNT ----------------

    async def delete_account(self, e=None):
        if not self.delete_confirm:
            self.delete_confirm = True
            self.snack("برای حذف دائمی حساب، دوباره روی دکمه بزن.")
            return

        self.delete_confirm = False

        try:
            await self.request(
                "DELETE",
                f"/account/{self.user_id}",
            )

            self.user_id = None
            self.user_name = ""
            self.contacts = []
            self.active_contact = None

            self.snack("حساب کاربری حذف شد.")
            self.show_start()

        except Exception as ex:
            self.snack(self.error_text(ex))


def main(page: ft.Page):
    MaxSMS(page)


ft.run(main)
