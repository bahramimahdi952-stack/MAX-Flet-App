import flet as ft
from library.password_random import *
import pyperclip as clipboard


def main(pg: ft.Page):
    pg.window.icon = "icon.png"
    def btn_click(e):
        text_password.value = random_password(
            int(slider_number.value),
            str_lower.value,
            str_upper.value,
            str_digits.value,
            str_chars.value
        )

        pg.update()

    def copy_password_change(e):
        if text_password.value:
            clipboard.copy(text_password.value)

            txt_snack.value = "رمز با موفقیت کپی شد"
            snack_bar.open = True
            pg.update()

            pg.show_dialog(snack_bar)

    def slider_on(e):
        lbl_slider.value = f"طول رمز : {int(e.control.value)}"
        pg.update()

    def slider_on_end(e):
        lbl_slider.value = f"طول رمز : {int(e.control.value)}"
        btn_click(e)
        pg.update()

        pg.update()

    pg.title = "max password"
    pg.rtl = True
    pg.window.height = 720
    pg.window.width = 400
    pg.window.max_height = 720
    pg.window.max_width = 400
    str_lower = ft.CupertinoSwitch(label=" حروف الفبا کوچک ")
    str_upper = ft.CupertinoSwitch(label=" حروف الفبا بزرگ ")
    str_digits = ft.CupertinoSwitch(label=" ارقام 0 تا 9 ")
    str_chars = ft.CupertinoSwitch(label=" کارکتر های ویژه ")

    lbl = ft.Text(
        value="مکس رمز",
        size=32,
        width=pg.window.width,
        text_align=ft.TextAlign.CENTER,
        color=ft.Colors.BLUE
    )

    btn_ge = ft.Button(
        content="تولید رمز عبور",
        on_click=btn_click,
        width=pg.window.width,
        height=60
    )

    slider_number = ft.Slider(value=8, min=4, max=32, divisions=28, label="{value}", on_change=slider_on,
                              on_change_end=slider_on_end)
    lbl_slider = ft.Text(value=f"طول رمز : {slider_number.value}",
                         size=14)
    btn_copy = ft.Button(
        content="کپی کردن رمز",
        on_click=copy_password_change,
        width=pg.window.width,
        height=60
    )

    text_password = ft.TextField(
        hint_text="",
        text_align=ft.TextAlign.CENTER,
        border=ft.OutlineInputBorder(
            border_radius=15
        ),
        height=60,
        width=399,
        password=True,
        can_reveal_password=True,
        text_size=17
    )
    col_sw = ft.Column(
        controls=[lbl, text_password, lbl_slider, slider_number, str_lower, str_upper, str_digits, str_chars, btn_ge,
                  btn_copy],
        # height=260,
        spacing=20,
    )

    txt_snack = ft.Text(value="کپی شد")

    icon = ft.Icon(
        ft.Icons.COPY,
        color=ft.Colors.BLACK
    )

    row_snack = ft.Row(
        controls=[icon, txt_snack]
    )

    snack_bar = ft.SnackBar(
        content=row_snack,
        duration=500
    )
    pg.add(col_sw)
    pg.update()


ft.run(main)
