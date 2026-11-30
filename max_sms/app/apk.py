
import asyncio
import json
import urllib.error
import urllib.parse
import urllib.request

import flet as ft


APP_TITLE = "MAX SMS"
DEFAULT_SERVER = "http://192.168.1.100:8000"
BLUE = "#2463EB"
LIGHT_BG = "#F1F5F9"
TEXT = "#111827"
MUTED = "#64748B"


class MaxSMS:
    def __init__(self, page: ft.Page):
        self.page = page
        self.server = DEFAULT_SERVER
        self.api_key = ""
        self.user_id = 0
        self.contacts = []
        self.active_contact = None
        self.refresh_task = None

        self.page.title = APP_TITLE
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = LIGHT_BG
        self.page.padding = 0
        self.page.rtl = True
        self.page.window_width = 420
        self.page.window_height = 820

        self.show_setup()

    async def request(self, method, path, payload=None):
        def do_request():
            url = self.server.rstrip("/") + path
            data = None if payload is None else json.dumps(payload).encode("utf-8")

            headers = {
                "X-API-Key": self.api_key,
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

            with urllib.request.urlopen(req, timeout=9) as response:
                raw = response.read().decode("utf-8")
                return json.loads(raw) if raw else None

        return await asyncio.to_thread(do_request)

    def snack(self, message):
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(message)
        )
        self.page.snack_bar.open = True
        self.page.update()

    def show_setup(self):
        self.page.controls.clear()

        server_field = ft.TextField(
            label="آدرس سرور",
            value=self.server,
            border_radius=12,
        )

        key_field = ft.TextField(
            label="کلید API سرور",
            password=True,
            can_reveal_password=True,
            border_radius=12,
        )

        id_field = ft.TextField(
            label="شناسه حساب کاربری",
            hint_text="مثلاً 1001",
            keyboard_type=ft.KeyboardType.NUMBER,
            border_radius=12,
        )

        status = ft.Text("", color=MUTED, size=12)

        async def connect(_):
            self.server = server_field.value.strip().rstrip("/")
            self.api_key = key_field.value.strip()

            try:
                self.user_id = int(id_field.value.strip())

                if self.user_id <= 0:
                    raise ValueError()

            except Exception:
                status.value = "شناسه کاربری معتبر وارد کن."
                self.page.update()
                return

            if not self.server.startswith(("http://", "https://")) or not self.api_key:
                status.value = "آدرس سرور و کلید API را کامل وارد کن."
                self.page.update()
                return

            button.disabled = True
            status.value = "در حال اتصال به MAX SMS Server..."
            self.page.update()

            try:
                await self.request(
                    "GET",
                    f"/inbox/{self.user_id}"
                )

                await self.load_home()

            except urllib.error.HTTPError as ex:
                detail = ex.read().decode("utf-8", "ignore")
                status.value = f"خطای سرور {ex.code}: {detail[:180]}"
                button.disabled = False
                self.page.update()

            except Exception as ex:
                status.value = f"اتصال برقرار نشد: {ex}"
                button.disabled = False
                self.page.update()

        button = ft.Button(
            "اتصال و ورود",
            icon=ft.Icons.LOGIN,
            bgcolor=BLUE,
            color="white",
            height=48,
            on_click=connect,
        )

        self.page.add(
            ft.Container(
                expand=True,
                padding=24,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    [
                        ft.Container(
                            width=76,
                            height=76,
                            bgcolor=BLUE,
                            border_radius=24,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.FORUM_ROUNDED,
                                color="white",
                                size=38,
                            ),
                        ),
                        ft.Text(
                            "MAX SMS",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color=BLUE,
                        ),
                        ft.Text(
                            "پیام‌رسان محلی شما",
                            color=MUTED,
                            size=14,
                        ),
                        ft.Container(height=12),
                        server_field,
                        key_field,
                        id_field,
                        button,
                        status,
                        ft.Text(
                            "نسخه اندروید به همان سرور نسخه ویندوز متصل می‌شود.",
                            size=11,
                            color=MUTED,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=12,
                    scroll=ft.ScrollMode.AUTO,
                ),
            )
        )

        self.page.update()

    async def load_home(self):
        self.contacts = await self.request(
            "GET",
            f"/contacts/{self.user_id}",
        )
        self.show_home()

    def show_home(self):
        self.page.controls.clear()

        search = ft.TextField(
            hint_text="جست‌وجوی مخاطب...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=14,
            on_change=lambda e: self.filter_contacts(e.control.value),
        )

        self.contact_list = ft.Column(
            spacing=7,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        self.search_field = search

        self.page.add(
            ft.Column(
                [
                    ft.Container(
                        bgcolor=BLUE,
                        padding=ft.Padding.symmetric(
                            horizontal=18,
                            vertical=18,
                        ),
                        content=ft.Row(
                            [
                                ft.Column(
                                    [
                                        ft.Text(
                                            "MAX SMS",
                                            color="white",
                                            size=23,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                        ft.Text(
                                            f"شناسه شما: {self.user_id}",
                                            color="#DCE8FF",
                                            size=12,
                                        ),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.REFRESH,
                                    icon_color="white",
                                    tooltip="بروزرسانی",
                                    on_click=self.refresh_home,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ),
                    ft.Container(
                        padding=14,
                        expand=True,
                        content=ft.Column(
                            [
                                search,
                                ft.Text(
                                    "گفت‌وگوها و مخاطبین",
                                    size=17,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT,
                                ),
                                self.contact_list,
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

        self.filter_contacts("")
        self.page.update()

    def filter_contacts(self, query):
        if not hasattr(self, "contact_list"):
            return

        self.contact_list.controls.clear()

        q = (query or "").strip().casefold()
        rows = self.contacts or []

        filtered = [
            c for c in rows
            if q in str(c.get("name", "")).casefold()
            or q in str(c.get("user_id", ""))
        ]

        for c in filtered:
            cid = int(c["user_id"])
            name = str(c.get("name") or cid)

            self.contact_list.controls.append(
                ft.Container(
                    bgcolor="white",
                    border_radius=14,
                    padding=12,
                    on_click=lambda e, uid=cid, uname=name: self.open_chat(
                        uid,
                        uname,
                    ),
                    content=ft.Row(
                        [
                            ft.Container(
                                width=46,
                                height=46,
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
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT,
                                    ),
                                    ft.Text(
                                        f"شناسه: {cid}",
                                        size=11,
                                        color=MUTED,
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
                    padding=24,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "مخاطبی پیدا نشد.",
                        color=MUTED,
                    ),
                )
            )

        self.page.update()

    async def refresh_home(self, _=None):
        try:
            self.contacts = await self.request(
                "GET",
                f"/contacts/{self.user_id}",
            )

            self.filter_contacts(self.search_field.value)
            self.snack("فهرست مخاطبین بروزرسانی شد.")

        except Exception as ex:
            self.snack(f"خطا در بروزرسانی: {ex}")

    async def open_chat(self, contact_id, contact_name):
        self.active_contact = (contact_id, contact_name)
        self.show_chat_shell()
        await self.load_messages()

    def show_chat_shell(self):
        cid, name = self.active_contact

        self.page.controls.clear()

        self.chat_messages = ft.Column(
            spacing=9,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        self.message_input = ft.TextField(
            hint_text="پیامت را بنویس...",
            expand=True,
            border_radius=18,
            min_lines=1,
            max_lines=4,
            on_submit=self.send_message,
        )

        self.page.add(
            ft.Column(
                [
                    ft.Container(
                        bgcolor=BLUE,
                        padding=ft.Padding.symmetric(
                            horizontal=10,
                            vertical=10,
                        ),
                        content=ft.Row(
                            [
                                ft.IconButton(
                                    icon=ft.Icons.ARROW_BACK,
                                    icon_color="white",
                                    on_click=lambda _: self.show_home(),
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            name,
                                            color="white",
                                            weight=ft.FontWeight.BOLD,
                                            size=17,
                                        ),
                                        ft.Text(
                                            f"شناسه: {cid}",
                                            color="#DCE8FF",
                                            size=11,
                                        ),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.REFRESH,
                                    icon_color="white",
                                    on_click=self.load_messages,
                                ),
                            ]
                        ),
                    ),
                    ft.Container(
                        expand=True,
                        padding=12,
                        content=self.chat_messages,
                    ),
                    ft.Container(
                        bgcolor="white",
                        padding=10,
                        content=ft.Row(
                            [
                                self.message_input,
                                ft.IconButton(
                                    icon=ft.Icons.SEND_ROUNDED,
                                    icon_color="white",
                                    bgcolor=BLUE,
                                    on_click=self.send_message,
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

        self.page.update()

    async def load_messages(self, _=None):
        if not self.active_contact:
            return

        cid, _name = self.active_contact

        try:
            messages = await self.request(
                "GET",
                f"/messages/{self.user_id}/{cid}",
            )

            self.chat_messages.controls.clear()

            for item in messages:
                mine = int(item["sender_id"]) == self.user_id

                bubble = ft.Container(
                    bgcolor=BLUE if mine else "white",
                    padding=ft.Padding.symmetric(
                        horizontal=13,
                        vertical=9,
                    ),
                    border_radius=ft.BorderRadius.all(14),
                    width=None,
                    content=ft.Column(
                        [
                            ft.Text(
                                item.get("message", ""),
                                color="white" if mine else TEXT,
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
            self.snack(f"خطا در دریافت پیام‌ها: {ex}")

    async def send_message(self, _=None):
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
            self.snack(f"ارسال پیام ناموفق بود: {ex}")

        finally:
            self.message_input.disabled = False
            self.page.update()


def main(page: ft.Page):
    MaxSMS(page)


ft.run(main)
