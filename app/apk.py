
import flet as ft
from library.password_random import random_password


def main(pg: ft.Page):
    pg.window.icon = "icon.png"
    pg.title = "MAX PASSWORD"
    pg.rtl = True
    pg.padding = 20

    def btn_click(e):
        if not any([
            str_lower.value,
            str_upper.value,
            str_digits.value,
            str_chars.value
        ]):
            text_password.value = ""
            txt_status.value = "لطفاً حداقل یک گزینه انتخاب کنید"
            txt_status.visible = True
            pg.update()
            return

        text_password.value = random_password(
            int(slider_number.value),
            str_lower.value,
            str_upper.value,
            str_digits.value,
            str_chars.value
        )

        txt_status.visible = False
        pg.update()


    async def copy_password_change(e):
        if text_password.value:
            await pg.clipboard.set(text_password.value)

            txt_status.value = "رمز با موفقیت کپی شد"
            txt_status.visible = True
            pg.update()

    def slider_on(e):
        lbl_slider.value = f"طول رمز: {int(e.control.value)}"
        pg.update()

    def slider_on_end(e):
        lbl_slider.value = f"طول رمز: {int(e.control.value)}"
        btn_click(e)


    str_lower = ft.CupertinoSwitch(
        label="حروف الفبای کوچک"
    )

    str_upper = ft.CupertinoSwitch(
        label="حروف الفبای بزرگ"
    )

    str_digits = ft.CupertinoSwitch(
        label="ارقام 0 تا 9"
    )

    str_chars = ft.CupertinoSwitch(
        label="کاراکترهای ویژه"
    )

    # عنوان
    lbl = ft.Text(
        value="مکس رمز",
        size=32,
        text_align=ft.TextAlign.CENTER,
        color=ft.Colors.BLUE
    )

    # اسلایدر
    slider_number = ft.Slider(
        value=8,
        min=4,
        max=32,
        divisions=28,
        label="{value}",
        on_change=slider_on,
        on_change_end=slider_on_end
    )

    lbl_slider = ft.Text(
        value=f"طول رمز: {int(slider_number.value)}",
        size=14
    )

    # نمایش رمز
    text_password = ft.TextField(
        hint_text="رمز تولیدشده",
        text_align=ft.TextAlign.CENTER,
        border=ft.OutlineInputBorder(
            border_radius=15
        ),
        height=60,
        password=True,
        can_reveal_password=True,
        text_size=17
    )

    # پیام وضعیت
    txt_status = ft.Text(
        value="",
        color=ft.Colors.GREEN,
        visible=False,
        text_align=ft.TextAlign.CENTER
    )

    # دکمه تولید
    btn_ge = ft.Button(
        content="تولید رمز عبور",
        on_click=btn_click,
        height=60
    )

    # دکمه کپی
    btn_copy = ft.Button(
        content="کپی کردن رمز",
        on_click=copy_password_change,
        height=60
    )

    # چیدمان اصلی
    col_sw = ft.Column(
        controls=[
            lbl,
            text_password,
            lbl_slider,
            slider_number,
            str_lower,
            str_upper,
            str_digits,
            str_chars,
            btn_ge,
            btn_copy,
            txt_status
        ],
        spacing=20,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        scroll=ft.ScrollMode.AUTO,
        expand=True
    )

    pg.add(col_sw)
    pg.update()


ft.run(main)
