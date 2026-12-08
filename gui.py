import time
import FreeSimpleGUI as sg

import functions
import core
import printer


def open_compress_modal():
    modal_layout = [
        [sg.Text("Назва архіву:")],
        [sg.Input(default_text="games", key="archive_name")],
        [sg.Button("Створити", key="create"), sg.Button("Скасувати", key="cancel")],
    ]
    modal_window = sg.Window("Архівування", modal_layout, modal=True)
    try:
        while True:
            event, values = modal_window.read()
            if event in (sg.WIN_CLOSED, "cancel"):
                return None
            if event == "create":
                name = values["archive_name"].strip()
                if not name:
                    sg.popup_error("Введіть назву архіву")
                    continue
                return name
    finally:
        modal_window.close()


def game_labels(games):
    return [functions.game_label(i, game) for i, game in enumerate(games, start=1)]


def character_labels(game):
    return [f"{i}. {c['name']}" for i, c in enumerate(game["characters"], start=1)]


def refresh_games(window, games, select=None):
    window["games"].update(
        values=game_labels(games), set_to_index=[] if select is None else select
    )
    refresh_details(window, games, select)


def refresh_details(window, games, game_index, char_select=None):
    """Оновлює праву частину: опис гри та список персонажів."""
    if game_index is None or game_index >= len(games):
        window["details"].update(value="")
        window["characters"].update(values=[])
        return
    game = games[game_index]
    window["details"].update(
        value=f"{game['title']}\n\n{game['description']}\n\n"
        f"Середній час проходження: {functions.format_playtime(game['playtime'])}"
    )
    window["characters"].update(
        values=character_labels(game),
        set_to_index=[] if char_select is None else char_select,
    )


def selected(window, key):
    indexes = window[key].get_indexes()
    return indexes[0] if indexes else None


def main():
    functions.ensure_storage()
    games = functions.get_games()

    left = [
        [sg.Text("Ігри")],
        [sg.Listbox(values=game_labels(games), key="games", size=(38, 10), enable_events=True)],
    ]
    right = [
        [sg.Text("Деталі гри")],
        [sg.Multiline(key="details", size=(48, 6), disabled=True)],
        [sg.Text("Персонажі")],
        [sg.Listbox(values=[], key="characters", size=(48, 4), enable_events=True)],
    ]

    layout = [
        [sg.Text(time.strftime("%d.%m.%Y %H:%M:%S"), key="clock")],
        [sg.Text("Назва гри", size=(14, 1)), sg.Input(key="title")],
        [sg.Text("Опис гри", size=(14, 1)), sg.Input(key="description")],
        [
            sg.Text("Час проходження, год", size=(14, 1)),
            sg.Input(key="playtime", size=(8, 1)),
            sg.Button("Додати гру", key="add_game"),
            sg.Button("Змінити час", key="set_time"),
        ],
        [sg.Column(left), sg.Column(right)],
        [sg.Text("Ім'я персонажа", size=(14, 1)), sg.Input(key="char_name")],
        [sg.Text("Опис персонажа", size=(14, 1)), sg.Input(key="char_desc")],
        [
            sg.Button("Додати персонажа", key="add_char"),
            sg.Button("Змінити опис", key="edit_char"),
            sg.Button("Середній час", key="average"),
            sg.Button("Архівувати", key="compress"),
            sg.Button("Друк PDF", key="print_pdf"),
            sg.Button("Вихід", key="exit"),
        ],
    ]
    window = sg.Window("Каталог ігор", layout, font=("Helvetica", 14))

    while True:
        event, values = window.read(timeout=200)
        window["clock"].update(value=time.strftime("%d.%m.%Y %H:%M:%S"))
        if event in (sg.WIN_CLOSED, "exit"):
            break

        game_index = selected(window, "games")
        char_index = selected(window, "characters")

        if event == "add_game":
            try:
                core.add_game(
                    games,
                    values["title"].strip(),
                    values["description"].strip(),
                    core.parse_playtime(values["playtime"]),
                )
            except ValueError as error:
                sg.popup_error(str(error))
                continue
            for key in ("title", "description", "playtime"):
                window[key].update(value="")
            refresh_games(window, games, len(games) - 1)
        elif event == "games":
            refresh_details(window, games, game_index)
        elif event == "characters":
            if game_index is not None and char_index is not None:
                character = games[game_index]["characters"][char_index]
                window["char_name"].update(value=character["name"])
                window["char_desc"].update(value=character["description"])
        elif event == "set_time":
            if game_index is None:
                sg.popup_error("Оберіть гру")
                continue
            try:
                core.set_playtime(games, game_index + 1, core.parse_playtime(values["playtime"]))
            except ValueError as error:
                sg.popup_error(str(error))
                continue
            window["playtime"].update(value="")
            refresh_games(window, games, game_index)
        elif event == "add_char":
            if game_index is None:
                sg.popup_error("Оберіть гру")
                continue
            try:
                core.add_character(
                    games, game_index + 1,
                    values["char_name"].strip(), values["char_desc"].strip(),
                )
            except ValueError as error:
                sg.popup_error(str(error))
                continue
            window["char_name"].update(value="")
            window["char_desc"].update(value="")
            refresh_details(window, games, game_index)
        elif event == "edit_char":
            if game_index is None or char_index is None:
                sg.popup_error("Оберіть гру та персонажа")
                continue
            try:
                core.edit_character(
                    games, game_index + 1, char_index + 1, values["char_desc"].strip()
                )
            except ValueError as error:
                sg.popup_error(str(error))
                continue
            refresh_details(window, games, game_index, char_index)
        elif event == "average":
            average, amount = functions.average_playtime(games)
            if average is None:
                sg.popup("Ще немає ігор із вказаним часом проходження")
            else:
                sg.popup(f"Середній час проходження: {average:.1f} год\nІгор з часом: {amount}")
        elif event == "print_pdf":
            try:
                pdf_path = printer.save_pdf(games)
            except (ValueError, OSError) as error:
                sg.popup_error(str(error))
            else:
                sg.popup("PDF збережено:", str(pdf_path))
        elif event == "compress":
            archive_name = open_compress_modal()
            if archive_name is not None:
                try:
                    archive_path = core.make_archive(archive_name)
                except (ValueError, OSError) as error:
                    sg.popup_error(str(error))
                else:
                    sg.popup("Архів створено:", str(archive_path))

    window.close()
    print("До побачення!")


if __name__ == "__main__":
    main()
