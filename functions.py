import json
import math
import os

FILEPATH = "data/games.json"


def ensure_storage(filepath=FILEPATH):
    """Створює папку та порожній файл каталогу, якщо їх ще немає."""
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)
    if not os.path.exists(filepath):
        write_games([], filepath)


def get_games(filepath=FILEPATH):
    """Зчитує файл і повертає список ігор.

    Старі записи без поля playtime / characters доповнюються.
    :param filepath: необов'язковий шлях до JSON-файла
    :return: список словників
    """
    ensure_storage(filepath)
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        print("Файл пошкоджений або порожній.")
        return []

    if not isinstance(data, list):
        return []

    for game in data:
        game.setdefault("description", "")
        game.setdefault("playtime", None)
        game.setdefault("characters", [])
    return data


def write_games(games, filepath=FILEPATH):
    """Записує список ігор у JSON-файл."""
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(games, file, ensure_ascii=False, indent=4)


# середній час проходження гри
def average_playtime(games):
    """Середній час проходження (у годинах) за іграми, де його вказано.

    :param games: список ігор
    :return: (середнє, кількість ігор з часом) або (None, 0)
    """
    values = [
        game["playtime"]
        for game in games
        if isinstance(game.get("playtime"), (int, float))
    ]
    if not values:
        return None, 0
    average = sum(values) / len(values)
    if not math.isfinite(average):
        return None, 0
    return average, len(values)


def format_playtime(playtime):
    """Гарний запис часу проходження: '12 год' або '—'."""
    if playtime is None:
        return "—"
    return f"{playtime:g} год"


def game_label(number, game):
    """Рядок для списку: '1. Назва (12 год)'."""
    return f"{number}. {game['title']} ({format_playtime(game['playtime'])})"
