import functions
import core
import printer


def get_all_games():
    functions.ensure_storage()
    return functions.get_games()


def create_game(title, description, playtime_text):
    games = get_all_games()
    core.add_game(
        games,
        title.strip(),
        description.strip(),
        core.parse_playtime(playtime_text),
    )


def create_character(game_number, name, description):
    games = get_all_games()
    core.add_character(games, game_number, name.strip(), description.strip())


def update_character(game_number, char_number, description):
    games = get_all_games()
    core.edit_character(games, game_number, char_number, description.strip())


def update_playtime(game_number, playtime_text):
    games = get_all_games()
    core.set_playtime(games, game_number, core.parse_playtime(playtime_text))


def get_average_playtime():
    return functions.average_playtime(get_all_games())


def make_pdf():
    return printer.save_pdf(get_all_games())
