import streamlit as st

import functions
from web.controller import (
    get_all_games,
    create_game,
    create_character,
    update_character,
    update_playtime,
    get_average_playtime,
)


def bump():
    st.session_state["revision"] += 1
    st.rerun()


def render_app():
    st.title("Каталог ігор")
    if "revision" not in st.session_state:
        st.session_state["revision"] = 0
    revision = st.session_state["revision"]

    with st.form("add_game_form", clear_on_submit=True):
        title = st.text_input("Назва гри")
        description = st.text_area("Опис гри")
        playtime = st.text_input("Середній час проходження, год (необов'язково)")
        submitted = st.form_submit_button("Додати гру")
    if submitted:
        try:
            create_game(title, description, playtime)
        except ValueError as error:
            st.error(str(error))
        else:
            bump()

    games = get_all_games()
    average, amount = get_average_playtime()
    if average is None:
        st.caption("Середній час проходження: ще немає даних")
    else:
        st.metric("Середній час проходження, год", f"{average:.1f}", help=f"Ігор з часом: {amount}")

    if not games:
        st.info("Каталог порожній")

    for g, game in enumerate(games, start=1):
        with st.expander(f"{functions.game_label(g, game)}"):
            st.write(game["description"] or "Без опису")

            with st.form(f"time_form_{revision}_{g}"):
                new_time = st.text_input(
                    "Час проходження, год",
                    value="" if game["playtime"] is None else f"{game['playtime']:g}",
                    key=f"time_text_{revision}_{g}",
                )
                time_saved = st.form_submit_button("Зберегти час")
            if time_saved:
                try:
                    update_playtime(g, new_time)
                except (ValueError, IndexError) as error:
                    st.error(str(error) or "Такої гри вже немає")
                else:
                    bump()

            st.subheader("Персонажі")
            if not game["characters"]:
                st.info("Персонажів поки немає")
            for c, character in enumerate(game["characters"], start=1):
                st.markdown(f"**{c}. {character['name']}** — {character['description']}")
                with st.form(f"edit_char_{revision}_{g}_{c}"):
                    edited = st.text_input(
                        "Новий опис",
                        value=character["description"],
                        key=f"edit_text_{revision}_{g}_{c}",
                    )
                    saved = st.form_submit_button("Зберегти опис")
                if saved:
                    try:
                        update_character(g, c, edited)
                    except (ValueError, IndexError) as error:
                        st.error(str(error) or "Такого персонажа вже немає")
                    else:
                        bump()

            with st.form(f"add_char_{revision}_{g}", clear_on_submit=True):
                name = st.text_input("Ім'я персонажа")
                char_desc = st.text_input("Опис персонажа")
                added = st.form_submit_button("Додати персонажа")
            if added:
                try:
                    create_character(g, name, char_desc)
                except (ValueError, IndexError) as error:
                    st.error(str(error) or "Такої гри вже немає")
                else:
                    bump()
