import math
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

import functions


def parse_playtime(text):
    """Перетворює рядок на години (float); порожній рядок -> None."""
    text = str(text).strip().replace(",", ".")
    if not text:
        return None
    try:
        value = float(text)
    except ValueError:
        raise ValueError("Час має бути числом (години)")
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Час має бути додатним числом")
    return value


def get_game(games, number):
    """Повертає гру за номером від 1 або піднімає IndexError."""
    if number < 1 or number > len(games):
        raise IndexError
    return games[number - 1]


def add_game(games, title, description, playtime=None):
    """Додає гру і зберігає каталог; повертає None."""
    if not title:
        raise ValueError("Порожня назва гри")
    games.append({
        "title": title,
        "description": description,
        "playtime": playtime,
        "characters": [],
    })
    functions.write_games(games)


def add_character(games, number, name, description):
    """Додає персонажа до гри за номером від 1; повертає None."""
    game = get_game(games, number)
    if not name:
        raise ValueError("Порожнє ім'я персонажа")
    game["characters"].append({"name": name, "description": description})
    functions.write_games(games)


def edit_character(games, number, character_number, new_description):
    """Змінює опис персонажа (обидва номери — від 1); повертає None."""
    game = get_game(games, number)
    if character_number < 1 or character_number > len(game["characters"]):
        raise IndexError
    if not new_description:
        raise ValueError("Опис не може бути порожнім")
    game["characters"][character_number - 1]["description"] = new_description
    functions.write_games(games)


def set_playtime(games, number, playtime):
    """Встановлює середній час проходження гри (години); повертає None."""
    game = get_game(games, number)
    if playtime is None:
        raise ValueError("Введіть час проходження")
    game["playtime"] = playtime
    functions.write_games(games)


def count_games(games):
    """Повертає кількість ігор, не змінюючи каталог."""
    return len(games)


def clear_games(games):
    """Очищує переданий список і файл; повертає None."""
    games.clear()
    functions.write_games(games)


def backup_games(filepath=functions.FILEPATH):
    """Копіює файл каталогу і повертає шлях резервної копії.
    :param filepath: необов'язковий шлях до вихідного файла
    :return: об'єкт Path створеної копії
    """
    source = Path(filepath)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = source.with_name(f"{source.stem}-backup-{timestamp}{source.suffix}")
    shutil.copy2(source, backup)
    return backup


def make_archive(name):
    """Створює ZIP поточного файла каталогу і повертає шлях архіву."""
    name = name.strip()
    if not name or name in (".", "..") or "/" in name or "\\" in name:
        raise ValueError("Введіть назву без шляху до папки")
    source = Path(functions.FILEPATH)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    destination = source.with_name(f"{name}-{timestamp}.zip")
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(source, arcname=source.name)
    return destination
