import asyncio
import logging
import math
import random
import unicodedata
from dataclasses import dataclass

import flet as ft

logging.basicConfig(level=logging.INFO)
logging.getLogger("flet_components").setLevel(logging.INFO)

MAX_SEEDS = 250
rnd = random.Random(42)


def make_border_all(width: float, color: str) -> ft.Border:
    side = ft.BorderSide(width, color)
    return ft.Border(left=side, top=side, right=side, bottom=side)


def make_border_bottom(width: float, color: str) -> ft.Border:
    return ft.Border(bottom=ft.BorderSide(width, color))


def make_primary_button(text: str, icon_name: str, on_click) -> ft.Control:
    btn_cls = (
        getattr(ft, "FilledButton", None)
        or getattr(ft, "Button", None)
        or getattr(ft, "OutlinedButton")
    )
    try:
        return btn_cls(text, icon=icon_name, on_click=on_click)
    except TypeError:
        return btn_cls(text, on_click=on_click)


def make_secondary_button(text: str, data: str, on_click) -> ft.Control:
    btn_cls = (
        getattr(ft, "OutlinedButton", None)
        or getattr(ft, "Button", None)
        or getattr(ft, "TextButton")
    )
    return btn_cls(text, data=data, on_click=on_click)


def make_reel_spokes(angle_deg: float, color: str = "#E4E4EC") -> ft.Stack:
    """Dibuja un carrete con 3 aspas giratorias usando rotación y posición."""
    rad = math.radians(angle_deg)
    cx, cy = 32.0, 32.0
    radius = 18.0
    controls: list[ft.Control] = [
        ft.Container(
            width=14,
            height=14,
            border_radius=7,
            bgcolor="#0A0B10",
            border=make_border_all(2, color),
            left=cx - 7,
            top=cy - 7,
        )
    ]
    for i in range(3):
        theta = rad + i * (2.0 * math.pi / 3.0)
        x = cx + radius * math.cos(theta) - 4
        y = cy + radius * math.sin(theta) - 4
        controls.append(
            ft.Container(
                width=8,
                height=8,
                border_radius=4,
                bgcolor=color,
                left=x,
                top=y,
            )
        )
    return ft.Stack(controls=controls, width=64, height=64)


@dataclass
class EvaluationResult:
    raw: str
    normalized: str
    is_even: bool
    is_palindrome: bool
    outcome: str  # "win" | "odd_stuck" | "broken"


def normalize_word(text: str) -> str:
    """Ignora mayúsculas, tildes/diacríticos y espacios."""
    decomposed = unicodedata.normalize("NFD", text)
    without_accents = "".join(
        ch for ch in decomposed if unicodedata.category(ch) != "Mn"
    )
    return "".join(ch.lower() for ch in without_accents if not ch.isspace())


def evaluate_input(raw_text: str) -> EvaluationResult:
    cleaned = raw_text.strip()
    norm = normalize_word(cleaned)
    is_even = len(norm) > 0 and (len(norm) % 2 == 0)
    is_palindrome = len(norm) > 0 and (norm == norm[::-1])

    if not is_even:
        outcome = "odd_stuck"
    elif is_palindrome:
        outcome = "win"
    else:
        outcome = "broken"

    return EvaluationResult(
        raw=cleaned,
        normalized=norm,
        is_even=is_even,
        is_palindrome=is_palindrome,
        outcome=outcome,
    )


def main(page: ft.Page) -> None:
    page.title = "Casete palíndromo"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO

    busy = False
    seconds_elapsed = 0
    reel_angle = 0.0
    reel_speed = 0.0
    reel_color = "#E4E4EC"

    # --- Elementos del VHS ---
    counter_text = ft.Text(
        "00:00",
        size=24,
        weight=ft.FontWeight.BOLD,
        color="#FF6A5A",
    )
    label_text = ft.Text(
        "VHS",
        size=26,
        weight=ft.FontWeight.BOLD,
        color="#1B2233",
        text_align=ft.TextAlign.CENTER,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    reel_left_box = ft.Container(
        content=make_reel_spokes(0.0, "#E4E4EC"),
        width=64,
        height=64,
        border_radius=32,
        bgcolor="#181A24",
    )
    reel_right_box = ft.Container(
        content=make_reel_spokes(0.0, "#E4E4EC"),
        width=64,
        height=64,
        border_radius=32,
        bgcolor="#181A24",
    )
    tape_indicator = ft.Container(
        height=6,
        width=140,
        border_radius=3,
        bgcolor="#6B4A35",
        animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
    )
    cassette_card = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Container(height=10, bgcolor="#D62F86", border_radius=4),
                            ft.Container(height=4, bgcolor="#10A9A6", border_radius=2),
                            ft.Container(
                                content=label_text,
                                alignment=ft.Alignment(0, 0),
                                padding=ft.Padding(left=0, top=6, right=0, bottom=6),
                            ),
                        ],
                        spacing=2,
                    ),
                    bgcolor="#EFE4C8",
                    border_radius=6,
                    padding=6,
                ),
                ft.Container(
                    content=ft.Row(
                        [
                            reel_left_box,
                            tape_indicator,
                            reel_right_box,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor="#0A0B10",
                    border_radius=10,
                    padding=10,
                ),
            ],
            spacing=12,
        ),
        bgcolor="#16171D",
        border=make_border_all(2, "#000000"),
        border_radius=14,
        padding=14,
        width=340,
        offset=ft.Offset(0, 0),
        animate_offset=ft.Animation(350, ft.AnimationCurve.EASE_IN_OUT),
    )

    # --- Elementos del Televisor ---
    tv_big = ft.Text(
        "AV 1",
        size=44,
        weight=ft.FontWeight.BOLD,
        color="#D8FFFB",
        text_align=ft.TextAlign.CENTER,
    )
    tv_small = ft.Text(
        "Sin cinta",
        size=18,
        color="#D8FFFB",
        text_align=ft.TextAlign.CENTER,
    )
    letters_row = ft.Row(
        controls=[],
        wrap=True,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=6,
    )
    compare_caption = ft.Text(
        "",
        size=14,
        color="#9CE8E4",
        text_align=ft.TextAlign.CENTER,
    )
    tv_screen = ft.Container(
        content=ft.Column(
            [tv_big, letters_row, compare_caption, tv_small],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
        ),
        bgcolor="#0B2A9C",
        border_radius=14,
        padding=16,
        height=245,
        alignment=ft.Alignment(0, 0),
        animate=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
    )
    led_dot = ft.Container(
        width=12,
        height=12,
        border_radius=6,
        bgcolor="#6D5A44",
    )
    mode_text = ft.Text("STOP", size=18, weight=ft.FontWeight.BOLD, color="#2B1C0C")

    # --- Controles ---
    word_input = ft.TextField(
        label="Palabra de la etiqueta",
        hint_text="Por ejemplo: anna",
        max_length=24,
        expand=True,
    )
    status_text = ft.Text(
        "Ignora mayúsculas, tildes y espacios, así que también valen frases.",
        color="#97A2BF",
    )

    def update_reels_visuals() -> None:
        reel_left_box.content = make_reel_spokes(reel_angle, reel_color)
        reel_right_box.content = make_reel_spokes(-reel_angle * 1.15, reel_color)

    async def spin_reels_loop() -> None:
        nonlocal reel_angle
        while True:
            if reel_speed != 0.0:
                reel_angle = (reel_angle + reel_speed) % 360.0
                update_reels_visuals()
                page.update()
            await asyncio.sleep(0.05)

    def render_scan_tiles(
        norm: str,
        active_pair: tuple[int, int] | None = None,
        checked_pairs: dict[int, bool] | None = None,
        final_outcome: str | None = None,
    ) -> None:
        """Renderiza cada letra con su estado de comparación letra por letra."""
        checked = checked_pairs or {}
        n = len(norm)
        tiles: list[ft.Control] = []

        for idx, ch in enumerate(norm):
            mirror_idx = n - 1 - idx
            pair_key = min(idx, mirror_idx)
            is_active = active_pair is not None and idx in active_pair

            bg = "#06080FCC"
            fg = "#D8FFFB"
            border_col = "#35E0DC66"
            badge = str(idx + 1)

            if final_outcome == "win":
                fg = "#35E0DC"
                bg = "#042626DD"
                border_col = "#35E0DC"
            elif final_outcome == "broken":
                if pair_key in checked and not checked[pair_key]:
                    fg = "#FF4FA3"
                    bg = "#38071EED"
                    border_col = "#FF4FA3"
                else:
                    fg = "#D8FFFB"
                    border_col = "#35E0DC66"
            elif is_active:
                fg = "#0B1020"
                bg = "#FFE066"
                border_col = "#FFE066"
                badge = f"{idx + 1}↔{mirror_idx + 1}"
            elif pair_key in checked:
                if checked[pair_key]:
                    fg = "#35E0DC"
                    bg = "#062A2ACC"
                    border_col = "#35E0DC"
                else:
                    fg = "#FF4FA3"
                    bg = "#38071EDD"
                    border_col = "#FF4FA3"

            tiles.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(badge, size=10, color=fg),
                            ft.Text(
                                ch.upper(),
                                size=22,
                                weight=ft.FontWeight.BOLD,
                                color=fg,
                            ),
                        ],
                        spacing=0,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.Padding(left=8, top=3, right=8, bottom=4),
                    border=make_border_bottom(2, border_col),
                    bgcolor=bg,
                    border_radius=6,
                )
            )

        letters_row.controls = tiles

    def set_controls_disabled(disabled: bool) -> None:
        word_input.disabled = disabled
        insert_btn.disabled = disabled
        for chip in chips_row.controls:
            chip.disabled = disabled

    async def run_sequence(raw_value: str) -> None:
        nonlocal busy, seconds_elapsed, reel_speed, reel_color
        if busy:
            return

        cleaned = raw_value.strip()
        if not cleaned:
            status_text.value = "Escribe una palabra o frase antes de insertar la cinta."
            page.update()
            return

        busy = True
        set_controls_disabled(True)

        result = evaluate_input(cleaned)
        label_text.value = cleaned.upper()
        letters_row.controls = []
        compare_caption.value = ""
        tape_indicator.bgcolor = "#6B4A35"
        tape_indicator.width = 140
        reel_color = "#FFE066"
        reel_speed = 14.0

        # 1. Insertando cinta
        mode_text.value = "LOAD"
        led_dot.bgcolor = "#E5B94C"
        tv_screen.bgcolor = "#06080F"
        tv_big.value = "AV 1"
        tv_big.color = "#D8FFFB"
        tv_small.value = "Cargando cinta..."
        status_text.value = f"Insertando casete «{cleaned}»..."
        cassette_card.offset = ft.Offset(0, 0.08)
        page.update()
        await asyncio.sleep(0.45)

        cassette_card.offset = ft.Offset(0, 0)
        page.update()
        await asyncio.sleep(0.35)

        # 2. Lectura en el televisor
        mode_text.value = "PLAY"
        led_dot.bgcolor = "#35E0DC"
        reel_color = "#35E0DC"
        reel_speed = 22.0
        tv_big.value = f"{len(result.normalized)} LETRAS"
        tv_small.value = f"Normalizada: {result.normalized}"
        render_scan_tiles(result.normalized)
        page.update()

        # Avance del contador y recorrido letra por letra
        checked_pairs: dict[int, bool] = {}
        n = len(result.normalized)

        if result.outcome == "odd_stuck":
            for _ in range(2):
                seconds_elapsed += 1
                mm, ss = divmod(seconds_elapsed, 60)
                counter_text.value = f"{mm:02d}:{ss:02d}"
                page.update()
                await asyncio.sleep(0.45)

            reel_speed = 0.0
            reel_color = "#FF4FA3"
            update_reels_visuals()
            tape_indicator.bgcolor = "#B5835F"
            tape_indicator.width = 90
            tv_screen.bgcolor = "#000000"
            tv_big.value = "TRABADO"
            tv_big.color = "#FF4FA3"
            compare_caption.value = f"Total: {n} caracteres (impar)"
            tv_small.value = "Número impar de letras — Tele apagada"
            led_dot.bgcolor = "#FF4FA3"
            mode_text.value = "OFF"
            status_text.value = (
                f"El VHS se trabó y la tele se apagó: «{cleaned}» tiene "
                f"{n} letras (impar)."
            )
        else:
            half = n // 2
            for step in range(half):
                left_idx = step
                right_idx = n - 1 - step
                left_ch = result.normalized[left_idx]
                right_ch = result.normalized[right_idx]
                matches = left_ch == right_ch

                seconds_elapsed += 1
                mm, ss = divmod(seconds_elapsed, 60)
                counter_text.value = f"{mm:02d}:{ss:02d}"
                seed_sample = rnd.randint(1, MAX_SEEDS)
                logging.info(
                    "Comparando pos %s (%s) vs pos %s (%s) [semilla=%s]",
                    left_idx + 1,
                    left_ch,
                    right_idx + 1,
                    right_ch,
                    seed_sample,
                )

                compare_caption.value = (
                    f"Paso {step + 1}/{half}: pos {left_idx + 1} «{left_ch.upper()}» "
                    f"vs pos {right_idx + 1} «{right_ch.upper()}»"
                )
                render_scan_tiles(
                    result.normalized,
                    active_pair=(left_idx, right_idx),
                    checked_pairs=checked_pairs,
                )
                page.update()
                await asyncio.sleep(0.55)

                checked_pairs[step] = matches
                render_scan_tiles(
                    result.normalized,
                    active_pair=None,
                    checked_pairs=checked_pairs,
                )
                if matches:
                    compare_caption.value = (
                        f"Coinciden: «{left_ch.upper()}» == «{right_ch.upper()}»"
                    )
                    tape_indicator.width = max(60, 140 - (step + 1) * 12)
                else:
                    compare_caption.value = (
                        f"No coinciden: «{left_ch.upper()}» ≠ «{right_ch.upper()}»"
                    )
                    reel_speed = 0.0
                    reel_color = "#FF4FA3"
                    update_reels_visuals()
                    tape_indicator.bgcolor = "#FF4FA3"
                    tape_indicator.width = 45

                page.update()
                await asyncio.sleep(0.45)

                if not matches:
                    break

            if result.outcome == "win":
                render_scan_tiles(result.normalized, final_outcome="win")
                reel_color = "#35E0DC"
                reel_speed = 28.0
                tape_indicator.bgcolor = "#35E0DC"
                tape_indicator.width = 140
                tv_screen.bgcolor = "#0A3A3A"
                tv_big.value = "PALÍNDROMO"
                tv_big.color = "#35E0DC"
                compare_caption.value = f"Todas las {half} parejas simétricas coinciden"
                tv_small.value = "Longitud par y simétrica — Reproduciendo"
                led_dot.bgcolor = "#35E0DC"
                mode_text.value = "PLAY"
                status_text.value = (
                    f"¡Aceptada! «{cleaned}» tiene {n} letras "
                    "(número par) y es palíndromo."
                )
            else:
                render_scan_tiles(
                    result.normalized,
                    checked_pairs=checked_pairs,
                    final_outcome="broken",
                )
                reel_speed = 0.0
                reel_color = "#FF4FA3"
                update_reels_visuals()
                tape_indicator.bgcolor = "#FF4FA3"
                tv_screen.bgcolor = "#240718"
                tv_big.value = "CINTA ROTA"
                tv_big.color = "#FF4FA3"
                tv_small.value = "Longitud par, pero no es palíndromo"
                led_dot.bgcolor = "#FF4FA3"
                mode_text.value = "ERR"
                status_text.value = (
                    f"La cinta se rompió: «{cleaned}» tiene {n} "
                    "letras (par), pero no se lee igual al derecho y al revés."
                )

        busy = False
        set_controls_disabled(False)
        page.update()

    def handle_submit(_e: ft.ControlEvent) -> None:
        page.run_task(run_sequence, word_input.value or "")

    def handle_chip_click(e: ft.ControlEvent) -> None:
        chosen = str(e.control.data or "")
        word_input.value = chosen
        page.run_task(run_sequence, chosen)

    insert_btn = make_primary_button("Insertar", ft.Icons.PLAY_ARROW, handle_submit)
    word_input.on_submit = handle_submit

    chips_row = ft.Row(
        controls=[
            make_secondary_button("anna", "anna", handle_chip_click),
            make_secondary_button("acurruca", "acurruca", handle_chip_click),
            make_secondary_button("hola", "hola", handle_chip_click),
            make_secondary_button("ana", "ana", handle_chip_click),
        ],
        wrap=True,
        spacing=8,
    )

    vcr_section = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("VHS·PAR", size=20, weight=ft.FontWeight.BOLD, color="#E8ECF7"),
                        ft.Container(
                            content=counter_text,
                            bgcolor="#1A0807",
                            border=make_border_all(2, "#000000"),
                            border_radius=6,
                            padding=ft.Padding(left=10, top=4, right=10, bottom=4),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Container(
                    content=cassette_card,
                    bgcolor="#0B0C11",
                    border_radius=12,
                    padding=20,
                    alignment=ft.Alignment(0, 0),
                ),
            ],
            spacing=12,
        ),
        bgcolor="#232631",
        border=make_border_all(2, "#000000"),
        border_radius=18,
        padding=18,
        expand=True,
    )

    tv_section = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=tv_screen,
                    bgcolor="#15161B",
                    padding=10,
                    border_radius=20,
                ),
                ft.Row(
                    [
                        ft.Row([led_dot, mode_text], spacing=8),
                        ft.Text("AV 1", size=18, weight=ft.FontWeight.BOLD, color="#2B1C0C"),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            ],
            spacing=10,
        ),
        bgcolor="#A47744",
        border=make_border_all(2, "#3A2410"),
        border_radius=24,
        padding=16,
        expand=True,
    )

    page.add(
        ft.Column(
            [
                ft.Text("Casete palíndromo", size=34, weight=ft.FontWeight.BOLD),
                ft.Text(
                    "Escribe una palabra y mete la cinta. Si no tiene un número par de letras, "
                    "el VHS se traba y la tele se apaga. Si es par y se lee igual al derecho y al "
                    "revés, la tele la acepta y se reproduce; si no, la cinta se rompe.",
                    color="#97A2BF",
                ),
                ft.ResponsiveRow(
                    [
                        ft.Container(vcr_section, col={"sm": 12, "md": 6}),
                        ft.Container(tv_section, col={"sm": 12, "md": 6}),
                    ],
                    run_spacing=20,
                ),
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Row([word_input, insert_btn], spacing=10),
                            chips_row,
                            status_text,
                        ],
                        spacing=10,
                    ),
                    padding=ft.Padding(left=0, top=12, right=0, bottom=0),
                ),
            ],
            spacing=16,
        )
    )

    page.run_task(spin_reels_loop)


if __name__ == "__main__":
    if hasattr(ft, "app"):
        ft.app(main)
    else:
        ft.run(main)