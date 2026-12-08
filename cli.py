import argparse
import sys
from typing import Optional

import click
import typer

import commands
import functions


def repl():
    """Читає введення та передає кожну команду диспетчеру"""
    games = functions.get_games()
    while True:
        user_action = input(
            "add, addchar, show, details, edit, time, average, count, clear, backup, print, exit: "
        )
        if not commands.dispatch(games, user_action):
            break


def run(command, argument=""):
    """Виконує одну команду над свіжозавантаженим каталогом."""
    commands.dispatch(functions.get_games(), f"{command} {argument}")


# ---------- argparse ----------
def build_parser():
    parser = argparse.ArgumentParser(
        prog="python cli.py", description="Каталог ігор: діалог або команда під час запуску."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("show", help="Показати список ігор")
    p_add = sub.add_parser("add", help="Додати гру")
    p_add.add_argument("title", nargs="*", help="Назва гри (необов'язково)")
    for name, help_text in (
        ("details", "Деталі гри"),
        ("addchar", "Додати персонажа до гри"),
        ("edit", "Редагувати опис персонажа гри"),
        ("time", "Задати середній час проходження гри"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("number", type=int, help="Номер гри (1..n)")
    sub.add_parser("average", help="Середній час проходження")
    sub.add_parser("count", help="Порахувати ігри")
    sub.add_parser("clear", help="Очистити каталог")
    sub.add_parser("backup", help="Створити резервну копію")
    p_print = sub.add_parser("print", help="Зберегти список ігор у PDF")
    p_print.add_argument("filename", nargs="?", default="", help="Ім'я PDF (необов'язково)")
    sub.add_parser("repl", help="Запустити діалог")
    return parser


def run_from_args(args):
    """Передає розібрану команду до наявної логіки.

    :param args: результат parse_args(); обов'язковий параметр
    """
    if args.command == "repl":
        repl()
    elif args.command == "add":
        run("add", " ".join(args.title))
    elif args.command == "print":
        run("print", args.filename)
    elif args.command in ("details", "addchar", "edit", "time"):
        run(args.command, args.number)
    else:
        run(args.command)


# ---------- click ----------
@click.group(help="Той самий каталог ігор через Click.")
def click_cli():
    pass


@click_cli.command("show")
def click_show():
    run("show")


@click_cli.command("add")
@click.argument("title", nargs=-1)
def click_add(title):
    run("add", " ".join(title))


@click_cli.command("details")
@click.argument("number", type=int)
def click_details(number):
    run("details", number)


@click_cli.command("addchar")
@click.argument("number", type=int)
def click_addchar(number):
    run("addchar", number)


@click_cli.command("edit")
@click.argument("number", type=int)
def click_edit(number):
    run("edit", number)


@click_cli.command("time")
@click.argument("number", type=int)
def click_time(number):
    run("time", number)


@click_cli.command("average")
def click_average():
    run("average")


@click_cli.command("count")
def click_count():
    run("count")


@click_cli.command("clear")
def click_clear():
    run("clear")


@click_cli.command("backup")
def click_backup():
    run("backup")


@click_cli.command("print")
@click.argument("filename", required=False, default="")
def click_print(filename):
    run("print", filename)


@click_cli.command("repl")
def click_repl():
    repl()


# ---------- typer ----------
typer_app = typer.Typer(help="Той самий каталог ігор через Typer")


@typer_app.command("show")
def typer_show():
    run("show")


@typer_app.command("add")
def typer_add(title: Optional[list[str]] = typer.Argument(None)):
    run("add", " ".join(title or []))


@typer_app.command("details")
def typer_details(number: int):
    run("details", number)


@typer_app.command("addchar")
def typer_addchar(number: int):
    run("addchar", number)


@typer_app.command("edit")
def typer_edit(number: int):
    run("edit", number)


@typer_app.command("time")
def typer_time(number: int):
    run("time", number)


@typer_app.command("average")
def typer_average():
    run("average")


@typer_app.command("count")
def typer_count():
    run("count")


@typer_app.command("clear")
def typer_clear():
    run("clear")


@typer_app.command("backup")
def typer_backup():
    run("backup")


@typer_app.command("print")
def typer_print(filename: str = typer.Argument("")):
    run("print", filename)


@typer_app.command("repl")
def typer_repl():
    repl()


def main():
    """Готує сховище та запускає діалог"""
    functions.ensure_storage()

    if len(sys.argv) == 1:
        repl()
        return

    if sys.argv[1] == "click":
        click_cli(args=sys.argv[2:], prog_name="python cli.py click")
        return

    if sys.argv[1] == "typer":
        typer_app(args=sys.argv[2:], prog_name="python cli.py typer")
        return

    parser = build_parser()
    args = parser.parse_args()
    run_from_args(args)


if __name__ == "__main__":
    main()
    print("До побачення!")
