import io
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import qrcode
from fpdf import FPDF
from fpdf.fonts import FontFace

import functions

# Шрифт з кирилицею (стандартні шрифти fpdf українську не підтримують)
FONT_CANDIDATES = [
    "fonts/DejaVuSans.ttf",
    "DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]
FONT_NAME = "UA"

STATUS_DONE = "Час вказано"
STATUS_TODO = "Час не вказано"


def find_font():
    """Шукає TTF-шрифт із кирилицею; якщо його немає — ValueError."""
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return path
    raise ValueError(
        "Не знайдено шрифт з кирилицею. Покладіть DejaVuSans.ttf у папку fonts/"
    )


def build_dataframe(games):
    """Перетворює каталог на таблицю pandas: №, назва, статус, час, персонажі."""
    rows = []
    for number, game in enumerate(games, start=1):
        has_time = game.get("playtime") is not None
        rows.append({
            "№": number,
            "Назва": game["title"],
            "Статус": STATUS_DONE if has_time else STATUS_TODO,
            "Час": functions.format_playtime(game.get("playtime")),
            "Персонажів": len(game.get("characters", [])),
        })
    return pd.DataFrame(rows, columns=["№", "Назва", "Статус", "Час", "Персонажів"])


def make_qr(text):
    """Створює QR-код і повертає його як PNG у пам'яті."""
    image = qrcode.make(text)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


class CatalogPDF(FPDF):
    """PDF із власним верхнім і нижнім колонтитулами."""

    def header(self):
        self.set_font(FONT_NAME, size=9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, "Каталог ігор", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font(FONT_NAME, size=9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Сторінка {self.page_no()}/{{nb}}", align="C")


def build_pdf(games):
    """Формує PDF-документ зі списком ігор, статусами та QR-кодом."""
    if not games:
        raise ValueError("Каталог порожній — нічого друкувати")

    df = build_dataframe(games)
    done = int((df["Статус"] == STATUS_DONE).sum())
    average, _ = functions.average_playtime(games)
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    pdf = CatalogPDF()
    pdf.add_font(FONT_NAME, "", find_font())
    pdf.add_font(FONT_NAME, "B", find_font())
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.set_font(FONT_NAME, size=20)
    pdf.cell(0, 12, "Список ігор", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(FONT_NAME, size=10)
    pdf.cell(0, 6, f"Сформовано: {now}", new_x="LMARGIN", new_y="NEXT")
    summary = f"Усього: {len(df)}, з указаним часом: {done}, без часу: {len(df) - done}"
    if average is not None:
        summary += f", середній час: {average:.1f} год"
    pdf.cell(0, 6, summary, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Таблиця
    pdf.set_font(FONT_NAME, size=10)
    with pdf.table(
        col_widths=(10, 70, 40, 25, 30),
        text_align=("CENTER", "LEFT", "LEFT", "CENTER", "CENTER"),
        headings_style=FontFace(emphasis=None, fill_color=(230, 230, 230)),
    ) as table:
        header = table.row()
        for column in df.columns:
            header.cell(str(column))
        for _, record in df.iterrows():
            row = table.row()
            for value in record:
                row.cell(str(value))

    # QR-код
    qr_text = f"Каталог ігор | {now} | ігор: {len(df)} | з часом: {done}"
    pdf.ln(8)
    if pdf.get_y() > pdf.h - 65:
        pdf.add_page()
    pdf.set_font(FONT_NAME, size=10)
    pdf.cell(0, 6, "QR-код зі зведенням каталогу:", new_x="LMARGIN", new_y="NEXT")
    pdf.image(make_qr(qr_text), x=pdf.l_margin, y=pdf.get_y() + 2, w=35)
    return pdf


def save_pdf(games, filepath=None):
    """Зберігає PDF у файл і повертає шлях (Path)."""
    if not filepath:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filepath = Path(functions.FILEPATH).with_name(f"games-{stamp}.pdf")
    filepath = Path(filepath)
    if filepath.suffix.lower() != ".pdf":
        filepath = filepath.with_suffix(".pdf")
    pdf = build_pdf(games)
    if filepath.parent != Path(""):
        filepath.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(filepath))
    return filepath
