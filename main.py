"""Bac Libre calculator (Maroc) - Flet 0.28.3"""
import asyncio
import csv
from pathlib import Path

import flet as ft

CSV_FILE = Path(__file__).with_name("bac_maroc_libre_coefficients.csv")
SHARE = {"Regional": 0.25, "National": 0.75}

# Calm dark palette: neutral graphite surfaces + hairline borders + restrained accents
BG = "#111214"
SURFACE = "#181A1F"
SURFACE_HOVER = "#1F2229"
BORDER = "#262932"
TEXT = "#F2F3F5"
MUTED = "#8A8F9E"
SUBTLE = "#5C6170"

FILIERES = {  # code: (name, accent, soft_tint, icon)
    "PC": ("Sciences Physiques", "#3AA6B9", "#162A30", ft.Icons.SCIENCE_OUTLINED),
    "SVT": ("Sciences de la Vie et de la Terre", "#4CAF82", "#172A22", ft.Icons.ECO_OUTLINED),
    "SMA": ("Sciences Maths A", "#5B8DEF", "#192438", ft.Icons.FUNCTIONS),
    "SMB": ("Sciences Maths B", "#D97F54", "#2D1F1A", ft.Icons.ENGINEERING_OUTLINED),
}

ICONS = (  # (word in the subject name, icon); first match wins
    ("Arabe", ft.Icons.MENU_BOOK_OUTLINED),
    ("Français", ft.Icons.TRANSLATE),
    ("Islamique", ft.Icons.MOSQUE_OUTLINED),
    ("Histoire", ft.Icons.PUBLIC_OUTLINED),
    ("Traduction", ft.Icons.G_TRANSLATE),
    ("Mathematiques", ft.Icons.CALCULATE_OUTLINED),
    ("Physique-Chimie", ft.Icons.SCIENCE_OUTLINED),
    ("Vie et de la Terre", ft.Icons.ECO_OUTLINED),
    ("Ingenieur", ft.Icons.PRECISION_MANUFACTURING_OUTLINED),
    ("Philosophie", ft.Icons.PSYCHOLOGY_OUTLINED),
    ("Anglais", ft.Icons.LANGUAGE),
)


def icon_for(subject):
    return next((icon for word, icon in ICONS if word in subject), ft.Icons.SCHOOL_OUTLINED)


def short_name(subject):
    if "Etrangere 1" in subject:
        return "Français"
    if "Etrangere 2" in subject:
        return "Anglais"
    return subject


def load_subjects():
    """{filiere: {exam: [(subject, coef), ...]}}, sport left out."""
    data = {}
    with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if "(EPS)" in r["Subject"]:
                continue
            exams = data.setdefault(r["Filiere"], {"Regional": [], "National": []})
            exams[r["Exam_Type"]].append((short_name(r["Subject"]), int(r["Coefficient"])))
    return data


def compute(subjects, marks):
    """marks: {(exam, subject): mark}. Returns (secured, estimate, averages)."""
    secured, used_share, averages = 0.0, 0.0, {}
    for exam, items in subjects.items():
        total = sum(coef for _, coef in items)
        entered = [(marks[exam, n], coef) for n, coef in items if (exam, n) in marks]
        points = sum(m * coef for m, coef in entered)
        secured += SHARE[exam] * points / total
        if entered:
            averages[exam] = points / sum(coef for _, coef in entered)
            used_share += SHARE[exam]
    estimate = sum(SHARE[e] * a for e, a in averages.items()) / used_share if used_share else 0
    return secured, estimate, averages


def mention(avg):
    for limit, label, color in (
        (16, "Très bien", "#4CAF82"),
        (14, "Bien", "#5B8DEF"),
        (12, "Assez bien", "#9B8AF0"),
        (10, "Passable", "#D9A441"),
    ):
        if round(avg, 2) >= limit:
            return label, color
    return "Below 10, keep going", "#D96B5E"


def main(page: ft.Page):
    page.title = "Bac Libre Calculator"
    page.padding = 0
    page.bgcolor = BG
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width, page.window.height = 460, 820

    data = load_subjects()
    saved = {code: {} for code in data}  # marks kept while the app is open
    screen = ft.Container(expand=True, opacity=0, animate_opacity=140)
    nav = {"run": 0}

    async def fade_to(view, run):
        screen.opacity = 0
        screen.update()
        await asyncio.sleep(0.15)  # let the old page disappear
        if run != nav["run"]:  # another click happened
            return
        screen.content = view
        page.update()
        await asyncio.sleep(0.02)
        screen.opacity = 1
        screen.update()

    def show(view):
        nav["run"] += 1
        page.run_task(fade_to, view, nav["run"])

    def header(title, subtitle, color, back=None):
        texts = ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(width=8, height=8, bgcolor=color, border_radius=4),
                        ft.Text(title, size=20, weight=ft.FontWeight.W_700, color=TEXT),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text(subtitle, size=12, color=MUTED),
            ],
            spacing=2,
            expand=True,
        )
        arrow = (
            [
                ft.IconButton(
                    ft.Icons.ARROW_BACK_ROUNDED,
                    icon_color=TEXT,
                    icon_size=20,
                    on_click=back,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        bgcolor=SURFACE,
                        side=ft.BorderSide(1, BORDER),
                    ),
                )
            ]
            if back
            else []
        )
        return ft.Container(
            ft.Row(
                arrow + [texts],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(vertical=16, horizontal=18),
            bgcolor=BG,
            border=ft.border.only(bottom=ft.BorderSide(1, BORDER)),
        )

    def show_home(e=None):
        def make_hover(accent):
            def hover(e):
                over = e.data == "true"
                e.control.bgcolor = SURFACE_HOVER if over else SURFACE
                e.control.border = ft.border.all(1, accent if over else BORDER)
                e.control.update()
            return hover

        def card(title, subtitle, color, tint, icon, on_click):
            return ft.Container(
                ft.Row(
                    [
                        ft.Container(
                            ft.Icon(icon, color=color, size=22),
                            bgcolor=tint,
                            width=44,
                            height=44,
                            border_radius=12,
                            alignment=ft.alignment.center,
                        ),
                        ft.Column(
                            [
                                ft.Text(title, size=16, weight=ft.FontWeight.W_600, color=TEXT),
                                ft.Text(subtitle, size=12, color=MUTED),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=SUBTLE, size=20),
                    ],
                    spacing=14,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                bgcolor=SURFACE,
                border=ft.border.all(1, BORDER),
                border_radius=14,
                padding=ft.padding.symmetric(vertical=14, horizontal=16),
                ink=True,
                animate=ft.Animation(140, ft.AnimationCurve.EASE_OUT),
                on_hover=make_hover(color),
                on_click=on_click,
            )

        def pill(code):
            color = FILIERES[code][1]
            return ft.FilledButton(
                f"SM {code[-1]}",
                height=44,
                expand=True,
                style=ft.ButtonStyle(
                    bgcolor=FILIERES[code][2],
                    color=color,
                    side=ft.BorderSide(1, color),
                    shape=ft.RoundedRectangleBorder(radius=12),
                ),
                on_click=lambda e: show_filiere(code),
            )

        sm_choice = ft.Row(
            [pill(code) for code in ("SMA", "SMB") if code in data],
            spacing=10,
            visible=False,
            opacity=0,
            animate_opacity=200,
        )

        def toggle_sm(e):
            sm_choice.visible = not sm_choice.visible
            sm_choice.opacity = 0
            page.update()
            if sm_choice.visible:
                sm_choice.opacity = 1
                sm_choice.update()

        cards = [
            card(
                code,
                FILIERES[code][0],
                FILIERES[code][1],
                FILIERES[code][2],
                FILIERES[code][3],
                lambda e, code=code: show_filiere(code),
            )
            for code in ("SVT", "PC")
            if code in data
        ]
        cards.append(
            card(
                "SM",
                "Sciences Maths A ou B",
                FILIERES["SMA"][1],
                FILIERES["SMA"][2],
                FILIERES["SMA"][3],
                toggle_sm,
            )
        )

        view = ft.Column(
            [
                header("Bac Libre", "Choose your filière", "#5B8DEF"),
                ft.Container(
                    ft.Column(
                        [
                            ft.Text("SCIENTIFIC TRACKS", size=11, weight=ft.FontWeight.W_600, color=SUBTLE),
                            ft.Column(cards, spacing=10),
                            sm_choice,
                            ft.Container(height=8),
                            ft.Text(
                                "Regional 25% · National 75%",
                                size=12,
                                color=SUBTLE,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        spacing=14,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    expand=True,
                    padding=ft.padding.symmetric(vertical=24, horizontal=18),
                ),
            ],
            expand=True,
            spacing=0,
        )
        show(view)

    def show_filiere(code):
        name, color, tint, _ = FILIERES.get(code, (code, "#5B8DEF", "#192438", None))
        subjects, marks = data[code], saved[code]
        state = {"run": 0, "shown": compute(subjects, marks)[0]}

        ring = ft.ProgressRing(width=104, height=104, stroke_width=7, bgcolor=BORDER)
        score = ft.Text(size=24, weight=ft.FontWeight.W_700, color=TEXT)
        label = ft.Text(size=15, weight=ft.FontWeight.W_600)
        estimate_text = ft.Text(color=MUTED, size=12)
        averages_text = ft.Text(color=SUBTLE, size=12)
        impacts = {}  # (exam, subject): (text under the subject, coef, exam total)

        def draw(value):
            score.value = f"{value:.2f}"
            ring.value = value / 20

        def refresh():
            secured, estimate, averages = compute(subjects, marks)
            label.value, label.color = mention(estimate) if marks else ("Enter a mark", color)
            ring.color = label.color
            estimate_text.value = f"At your current level: {estimate:.2f} /20" if marks else ""
            averages_text.value = "   ·   ".join(
                f"{exam} {averages[exam]:.2f}" if exam in averages else f"{exam} –"
                for exam in SHARE
            )
            for key, (text, coef, total) in impacts.items():
                per_point = SHARE[key[0]] * coef / total
                text.value = (
                    f"Adds {marks[key] * per_point:.2f} to your Bac"
                    if key in marks
                    else f"+1 mark = +{per_point:.3f} on your Bac"
                )
            return secured

        async def animate_to(target, run):
            start = state["shown"]
            for step in range(1, 16):
                if run != state["run"]:  # the user typed again
                    return
                state["shown"] = start + (target - start) * (1 - (1 - step / 15) ** 3)
                draw(state["shown"])
                score.update()
                ring.update()
                await asyncio.sleep(0.02)

        def changed(e):
            field, key = e.control, e.control.data
            raw = (field.value or "").strip().replace(",", ".")
            marks.pop(key, None)
            field.error_text = None
            if raw:
                try:
                    number = float(raw)
                    if not 0 <= number <= 20:
                        raise ValueError
                    marks[key] = number
                except ValueError:
                    field.error_text = "0 - 20"
            target = refresh()
            state["run"] += 1
            page.update()
            page.run_task(animate_to, target, state["run"])

        rows, fields = [], []
        subject_list = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)

        def jump(e):  # Enter: go to the next subject
            i = fields.index(e.control) + 1
            if i < len(fields):
                subject_list.scroll_to(key=f"row{i}", duration=260)
                fields[i].focus()

        for exam_idx, (exam, items) in enumerate(subjects.items()):
            total = sum(coef for _, coef in items)
            rows.append(
                ft.Container(
                    ft.Row(
                        [
                            ft.Text(exam.upper(), size=11, weight=ft.FontWeight.W_700, color=MUTED),
                            ft.Container(
                                ft.Text(f"{SHARE[exam]:.0%}", size=11, weight=ft.FontWeight.W_600, color=color),
                                bgcolor=tint,
                                border_radius=6,
                                padding=ft.padding.symmetric(vertical=2, horizontal=7),
                            ),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    margin=ft.margin.only(top=14 if exam_idx else 4, bottom=2),
                )
            )
            for subject, coef in items:
                key = (exam, subject)
                impact = ft.Text(size=11, color=SUBTLE)
                impacts[key] = (impact, coef, total)
                field = ft.TextField(
                    hint_text="0–20",
                    width=76,
                    text_align=ft.TextAlign.CENTER,
                    border_radius=10,
                    border_color=BORDER,
                    focused_border_color=color,
                    cursor_color=color,
                    bgcolor=BG,
                    content_padding=ft.padding.symmetric(vertical=10, horizontal=8),
                    text_style=ft.TextStyle(size=15, weight=ft.FontWeight.W_600, color=TEXT),
                    hint_style=ft.TextStyle(size=13, color=SUBTLE),
                    data=key,
                    on_change=changed,
                    on_submit=jump,
                    autofocus=not fields,
                    value=f"{marks[key]:g}" if key in marks else "",
                    keyboard_type=ft.KeyboardType.NUMBER,
                )
                fields.append(field)
                rows.append(
                    ft.Container(
                        ft.Row(
                            [
                                ft.Container(
                                    ft.Icon(icon_for(subject), color=color, size=19),
                                    bgcolor=tint,
                                    width=38,
                                    height=38,
                                    border_radius=10,
                                    alignment=ft.alignment.center,
                                ),
                                ft.Column(
                                    [
                                        ft.Row(
                                            [
                                                ft.Text(
                                                    subject,
                                                    size=13.5,
                                                    weight=ft.FontWeight.W_500,
                                                    color=TEXT,
                                                    expand=True,
                                                ),
                                                ft.Container(
                                                    ft.Text(
                                                        f"×{coef}",
                                                        size=11,
                                                        weight=ft.FontWeight.W_600,
                                                        color=MUTED,
                                                    ),
                                                    bgcolor=BG,
                                                    border=ft.border.all(1, BORDER),
                                                    border_radius=6,
                                                    padding=ft.padding.symmetric(vertical=1, horizontal=6),
                                                ),
                                            ],
                                            spacing=8,
                                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        ),
                                        impact,
                                    ],
                                    spacing=3,
                                    expand=True,
                                ),
                                field,
                            ],
                            spacing=12,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor=SURFACE,
                        border=ft.border.all(1, BORDER),
                        padding=ft.padding.symmetric(vertical=10, horizontal=12),
                        border_radius=13,
                        key=f"row{len(fields) - 1}",
                    )
                )

        draw(state["shown"])
        refresh()
        summary = ft.Container(
            ft.Row(
                [
                    ft.Stack(
                        [
                            ring,
                            ft.Container(
                                score,
                                width=104,
                                height=104,
                                alignment=ft.alignment.center,
                            ),
                        ],
                        width=104,
                        height=104,
                    ),
                    ft.Column(
                        [
                            ft.Text("NOTE DU BAC (EMPTY = 0)", size=10.5, weight=ft.FontWeight.W_600, color=SUBTLE),
                            label,
                            estimate_text,
                            ft.Container(height=1, bgcolor=BORDER, margin=ft.margin.symmetric(vertical=2)),
                            averages_text,
                        ],
                        spacing=4,
                        expand=True,
                    ),
                ],
                spacing=18,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=SURFACE,
            border=ft.border.all(1, BORDER),
            padding=16,
            border_radius=16,
            margin=ft.margin.only(left=16, top=14, right=16, bottom=4),
        )
        subject_list.controls = [
            ft.Container(
                ft.Column(rows, spacing=8),
                padding=ft.padding.only(left=16, top=8, right=16, bottom=24),
            )
        ]
        view = ft.Column(
            [header(code, name, color, back=show_home), summary, subject_list],
            expand=True,
            spacing=0,
        )
        show(view)

    page.add(ft.SafeArea(screen, expand=True))
    show_home()


ft.app(target=main)