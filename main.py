import json

import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"

with open("weather_code.json", encoding="utf-8") as f:
    WEATHER_CODES = json.load(f)


def weather_card(date, code, temp_min, temp_max):
    min_text = "-"
    if temp_min != "":
        min_text = f"{temp_min}°C"

    max_text = "-"
    if temp_max != "":
        max_text = f"{temp_max}°C"

    return ft.Container(
        col={"xs": 6, "md": 4, "lg": 3},
        bgcolor=ft.Colors.WHITE,
        border_radius=10,
        padding=15,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(date, weight=ft.FontWeight.BOLD),
                ft.Image(src=WEATHER_CODES[code][0], width=60, height=40),
                ft.Text(WEATHER_CODES[code][3], size=12),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(min_text, color=ft.Colors.BLUE),
                        ft.Text("/"),
                        ft.Text(max_text, color=ft.Colors.RED),
                    ],
                ),
            ],
        ),
    )


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0

    area_json = requests.get(AREA_URL).json()
    centers = area_json["centers"]
    offices = area_json["offices"]

    message = ft.Text("地域を選択してください", size=18, weight=ft.FontWeight.BOLD)
    forecast_view = ft.ResponsiveRow(spacing=15, run_spacing=15)

    def show_forecast(e):
        office_code = e.control.data
        forecast_view.controls.clear()

        response = requests.get(FORECAST_URL.format(office_code))
        if response.status_code != 200:
            message.value = f"{offices[office_code]['name']}の天気予報はありません"
            page.update()
            return

        data_json = response.json()
        weekly = data_json[1]["timeSeries"]
        dates = weekly[0]["timeDefines"]
        codes = weekly[0]["areas"][0]["weatherCodes"]
        temps_min = weekly[1]["areas"][0]["tempsMin"]
        temps_max = weekly[1]["areas"][0]["tempsMax"]

        for i in range(len(dates)):
            forecast_view.controls.append(
                weather_card(dates[i][:10], codes[i], temps_min[i], temps_max[i])
            )

        message.value = f"{offices[office_code]['name']}の天気予報"
        page.update()

    area_list = ft.ExpansionTile(
        title=ft.Text("地域を選択", color=ft.Colors.WHITE),
        icon_color=ft.Colors.BLUE_200,
        collapsed_icon_color=ft.Colors.BLUE_200,
        expanded=True,
        controls=[
            ft.ExpansionTile(
                title=ft.Text(center["name"], color=ft.Colors.WHITE),
                subtitle=ft.Text(center_code, color=ft.Colors.WHITE_70),
                icon_color=ft.Colors.BLUE_200,
                collapsed_icon_color=ft.Colors.BLUE_200,
                controls=[
                    ft.ListTile(
                        title=ft.Text(offices[office_code]["name"], color=ft.Colors.WHITE),
                        subtitle=ft.Text(office_code, color=ft.Colors.WHITE_70),
                        data=office_code,
                        on_click=show_forecast,
                    )
                    for office_code in center["children"]
                ],
            )
            for center_code, center in centers.items()
        ],
    )

    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.WHITE),
        title=ft.Text("天気予報", color=ft.Colors.WHITE),
        center_title=False,
        bgcolor=ft.Colors.DEEP_PURPLE_900,
        actions=[ft.IconButton(icon=ft.Icons.MORE_HORIZ, icon_color=ft.Colors.WHITE)],
    )

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    width=220,
                    bgcolor=ft.Colors.BLUE_GREY,
                    content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[area_list]),
                ),
                ft.Container(
                    expand=True,
                    bgcolor=ft.Colors.BLUE_GREY_200,
                    padding=20,
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        controls=[message, forecast_view],
                    ),
                ),
            ],
        )
    )


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
