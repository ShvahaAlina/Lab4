import functions
import core
import printer


def ask_number(argument, prompt):
    """Бере номер з аргументу, а якщо його немає — питає у користувача."""
    text = argument.strip() or input(prompt).strip()
    try:
        return int(text)
    except ValueError:
        raise ValueError("Введіть ціле число")


def do_add(games, argument):
    """
    add [назва]

    Додає гру та зберігає каталог.
    :param games: поточний список ігор
    :param argument: назва гри (необов'язково, інакше спитаємо)
    :return: True — продовжувати діалог
    """
    title = argument.strip() or input("Назва гри: ").strip()
    if not title:
        print("\tВведіть назву гри")
        return True
    description = input("Опис гри: ").strip()
    playtime = core.parse_playtime(
        input("Середній час проходження, год (Enter — пропустити): ")
    )
    core.add_game(games, title, description, playtime)
    print("Гру додано!")
    return True


def do_show(games, argument):
    """Показує список ігор; argument не використовуємо; повертає True."""
    if not games:
        print("\tКаталог порожній")
    for number, game in enumerate(games, start=1):
        print(functions.game_label(number, game))
    return True


def do_details(games, argument):
    """
    details <number>

    Показує деталі гри та її персонажів.
    """
    number = ask_number(argument, "Номер гри: ")
    game = core.get_game(games, number)
    print("\nНазва:", game["title"])
    print("Опис:", game["description"])
    print("Середній час проходження:", functions.format_playtime(game["playtime"]))
    print("\nПерсонажі:")
    if not game["characters"]:
        print("\tПерсонажів поки немає")
        return True
    for i, character in enumerate(game["characters"], start=1):
        print(f"\n{i}. {character['name']}")
        print("Опис:", character["description"])
    return True


def do_addchar(games, argument):
    """
    addchar <number>

    Додає персонажа до гри за номером.
    """
    number = ask_number(argument, "Номер гри: ")
    core.get_game(games, number)
    name = input("Ім'я персонажа: ").strip()
    if not name:
        print("\tВведіть ім'я персонажа")
        return True
    description = input("Опис персонажа: ").strip()
    core.add_character(games, number, name, description)
    print("Персонажа додано!")
    return True


def do_edit(games, argument):
    """
    edit <number>

    Змінює опис персонажа обраної гри.
    """
    number = ask_number(argument, "Номер гри: ")
    game = core.get_game(games, number)
    if not game["characters"]:
        print("\tУ цій грі немає персонажів")
        return True
    for i, character in enumerate(game["characters"], start=1):
        print(f"{i}. {character['name']}")
    char_number = ask_number("", "Номер персонажа: ")
    if char_number < 1 or char_number > len(game["characters"]):
        raise IndexError
    description = input("Новий опис: ").strip()
    if not description:
        print("\tОпис не може бути порожнім")
        return True
    core.edit_character(games, number, char_number, description)
    print("Опис змінено!")
    return True


def do_time(games, argument):
    """
    time <number>

    Задає середній час проходження гри (у годинах).
    """
    number = ask_number(argument, "Номер гри: ")
    core.get_game(games, number)
    playtime = core.parse_playtime(input("Середній час проходження, год: "))
    core.set_playtime(games, number, playtime)
    print("Час збережено!")
    return True


def do_average(games, argument):
    """Показує середній час проходження за каталогом; повертає True."""
    average, amount = functions.average_playtime(games)
    if average is None:
        print("\tЩе немає ігор із вказаним часом проходження")
    else:
        print(f"Середній час проходження: {average:.1f} год (ігор з часом: {amount})")
    return True


def do_count(games, argument):
    """Показує кількість ігор; argument не використовуємо; повертає True."""
    print(f"Кількість ігор: {core.count_games(games)}")
    return True


def do_clear(games, argument):
    """Очищує каталог і файл; argument не використовуємо; повертає True."""
    core.clear_games(games)
    print("Каталог очищено.")
    return True


def do_backup(games, argument):
    """Копіює збережений файл; параметри не використовуємо; повертає True."""
    backup_file = core.backup_games()
    print(f"Резервну копію створено: {backup_file}")
    return True


def do_print(games, argument):
    """
    print [файл.pdf]

    Формує PDF зі списком ігор, статусами та QR-кодом.
    """
    try:
        path = printer.save_pdf(games, argument.strip() or None)
    except OSError as error:
        raise ValueError(f"Не вдалося зберегти PDF: {error}")
    print(f"PDF збережено: {path}")
    return True


def do_exit(games, argument):
    """Просить завершити діалог; повертає False."""
    return False


# Таблиця команд
COMMANDS = {
    "add": do_add,
    "addchar": do_addchar,
    "show": do_show,
    "details": do_details,
    "edit": do_edit,
    "time": do_time,
    "average": do_average,
    "count": do_count,
    "clear": do_clear,
    "backup": do_backup,
    "print": do_print,
    "exit": do_exit,
}


def dispatch(games, user_action):
    """
    Виконує одну команду.

    Повертає:
        True  — продовжувати REPL
        False — вийти (exit)

    :param games: поточний список ігор
    :param user_action: повний рядок введення користувача
    """
    text = user_action.strip()
    # сумісність зі старою назвою команди «add character»
    if text.lower().startswith("add character"):
        text = "addchar" + text[len("add character"):]

    parts = text.split(maxsplit=1)
    if not parts:
        print("Введіть команду")
        return True
    command = parts[0].lower()
    argument = parts[1] if len(parts) > 1 else ""

    handler = COMMANDS.get(command)
    if handler is None:
        print("Невідома команда")
        return True

    try:
        return handler(games, argument)
    except ValueError as error:
        print(f"\t{error}")
        return True
    except IndexError:
        print("\tНевірний номер")
        return True
