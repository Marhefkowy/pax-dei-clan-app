import math
import pandas as pd
import streamlit as st
from supabase import Client, create_client

# Konfiguracja strony
st.set_page_config(
    page_title="Pax Dei — Klanowy Magazyn", page_icon="⚔️", layout="wide"
)

# 1. POŁĄCZENIE Z BAZĄ DANYCH SUPABASE
SUPABASE_URL = "https://fnrqotolhpxqfwlkxjnp.supabase.co"
SUPABASE_KEY = "sb_publishable_1HDQ3w5Anaym6ornNZZSaw_UO4QakqV"


@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()


# --- FUNKCJE BAZODANOWE ---
def get_inventory_from_db():
    res = supabase.table("inventory").select("*").execute()
    return {row["item_name"]: row["quantity"] for row in res.data}


def update_item_qty(item_name, quantity):
    supabase.table("inventory").upsert(
        {"item_name": item_name, "quantity": quantity}
    ).execute()


def log_action(player_name, action_type, item_name, quantity):
    supabase.table("activity_log").insert(
        {
            "player_name": player_name,
            "action_type": action_type,
            "item_name": item_name,
            "quantity": quantity,
        }
    ).execute()


def get_logs_from_db():
    res = (
        supabase.table("activity_log")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return res.data


def get_all_players():
    res = supabase.table("players").select("*").execute()
    return res.data


def register_player(nick, password):
    supabase.table("players").insert(
        {
            "player_name": nick,
            "password": password,
            "is_approved": False,
            "is_admin": False,
            "is_moderator": False,
        }
    ).execute()


def approve_player(nick):
    supabase.table("players").update({"is_approved": True}).eq(
        "player_name", nick
    ).execute()


def delete_player(nick):
    supabase.table("players").delete().eq("player_name", nick).execute()


def update_player_password(nick, new_password):
    supabase.table("players").update({"password": new_password}).eq(
        "player_name", nick
    ).execute()


def update_player_mod_status(nick, is_mod):
    supabase.table("players").update({"is_moderator": is_mod}).eq(
        "player_name", nick
    ).execute()


# Pobranie danych
try:
    inventory = get_inventory_from_db()
    players_list = get_all_players()
    players_dict = {p["player_name"]: p for p in players_list}
except Exception as e:
    st.error("Błąd połączenia z bazą danych Supabase.")
    st.stop()

# --- AUTORYZACJA I PROFIL GRACZA (SIDEBAR) ---
st.sidebar.title("🔐 Logowanie Gracza")

if "user" not in st.session_state:
    st.session_state["user"] = None

if st.session_state["user"] is None:
    mode = st.sidebar.radio("Wybierz akcję:", ["Logowanie", "Rejestracja"])

    if mode == "Logowanie":
        approved_nicks = [
            p["player_name"] for p in players_list if p["is_approved"]
        ]
        login_nick = st.sidebar.selectbox(
            "Wybierz swój Nick:", ["-- Wybierz --"] + sorted(approved_nicks)
        )
        login_pass = st.sidebar.text_input("Hasło:", type="password")

        if st.sidebar.button("Zaloguj się"):
            if login_nick != "-- Wybierz --" and login_nick in players_dict:
                user_data = players_dict[login_nick]
                if user_data["password"] == login_pass:
                    st.session_state["user"] = user_data
                    st.sidebar.success(f"Zalogowano jako {login_nick}!")
                    st.rerun()
                else:
                    st.sidebar.error("Błędne hasło!")
            else:
                st.sidebar.warning("Wybierz swój nick!")

    elif mode == "Rejestracja":
        reg_nick = st.sidebar.text_input("Twój Nick z gry:")
        reg_pass = st.sidebar.text_input("Ustal swoje Hasło:", type="password")

        if st.sidebar.button("Stwórz Konto"):
            if reg_nick.strip() and reg_pass.strip():
                if reg_nick in players_dict:
                    st.sidebar.error("Ten Nick jest już zajęty!")
                else:
                    register_player(reg_nick.strip(), reg_pass.strip())
                    st.sidebar.success(
                        "Konto zostało utworzone! Oczekuje na akceptację przez Moderatora lub Admina."
                    )
            else:
                st.sidebar.warning("Wypełnij wszystkie pola!")
else:
    current_user = st.session_state["user"]
    if current_user["is_admin"]:
        role_label = "👑 Admin"
    elif current_user.get("is_moderator", False):
        role_label = "⚔️ Moderator"
    else:
        role_label = "🛡️ Gracz"

    st.sidebar.success(
        f"Zalogowany: **{current_user['player_name']}** ({role_label})"
    )

    if st.sidebar.button("🚪 Wyloguj się"):
        st.session_state["user"] = None
        st.rerun()

st.title("⚔️ Pax Dei — Klanowy Zarządca Magazynu")

# BLOKADA BEZPIECZEŃSTWA
if st.session_state["user"] is None:
    st.warning(
        "👈 Zaloguj się lub zarejestruj w panelu po lewej stronie, aby uzyskać dostęp do magazynu."
    )
    st.stop()

# 2. BAZA RECEPTUR
recipes = {
    "Steel Chopping Axe": {
        "ingredients": {
            "Fine Axe Handle": 1,
            "Steel Axe Head": 1,
            "Wrought Iron Nails": 10,
        },
        "yield": 1,
    },
    "Fine Axe Handle": {
        "ingredients": {
            "Bronze Nails": 10,
            "Leather Band": 5,
            "Long Wood Stock": 2,
        },
        "yield": 1,
    },
    "Bronze Nails": {"ingredients": {"Bronze Bar": 2}, "yield": 100},
    "Bronze Bar": {"ingredients": {"Bronze Ingot": 5}, "yield": 2},
    "Bronze Ingot": {
        "ingredients": {"Copper Ingot": 20, "Tin Ingot": 10},
        "yield": 20,
    },
}


def get_raw_requirements(item_name, amount=1):
    if item_name not in recipes:
        return {item_name: amount}

    recipe = recipes[item_name]
    batches = math.ceil(amount / recipe["yield"])

    requirements = {}
    for sub_item, sub_qty in recipe["ingredients"].items():
        total_needed = sub_qty * batches
        sub_reqs = get_raw_requirements(sub_item, total_needed)
        for req_item, req_qty in sub_reqs.items():
            requirements[req_item] = requirements.get(req_item, 0) + req_qty

    return requirements


# 3. ZAKŁADKI
tab_names = [
    "📦 Stan Magazynu",
    "🔨 Rzemiosło (Crafting)",
    "➕ Dostawa / Zużycie",
    "📜 Dziennik i Statystyki",
]

is_user_admin = st.session_state["user"]["is_admin"]
is_user_mod = st.session_state["user"].get("is_moderator", False)
can_manage = is_user_admin or is_user_mod

if can_manage:
    tab_names.append("🛡️ Panel Zarządzania")

tabs = st.tabs(tab_names)

# --- ZAKŁADKA 1: STAN MAGAZYNU ---
with tabs[0]:
    st.header("Aktualny Stan Skrzyń Klanowych (Live Sync)")

    df_inv = pd.DataFrame(
        list(inventory.items()),
        columns=["Przedmiot / Surowiec", "Ilość w Magazynie"],
    )

    st.dataframe(df_inv, width="stretch", hide_index=True)

    if st.button("🔄 Odśwież stany z bazy"):
        st.rerun()

# --- ZAKŁADKA 2: RZEMIOSŁO ---
with tabs[1]:
    st.header("Wytwarzanie Przedmiotów")

    col1, col2 = st.columns(2)

    with col1:
        target_item = st.selectbox(
            "Wybierz przedmiot do wytworzenia:", list(recipes.keys())
        )
        craft_amount = st.number_input(
            "Ile sztuk chcesz wytworzyć?", min_value=1, value=1, step=1
        )

        raw_reqs = get_raw_requirements(target_item, craft_amount)
        st.subheader("Wymagane surowce bazowe:")
        for req_item, req_qty in raw_reqs.items():
            st.write(f"- **{req_item}**: {req_qty} szt.")

    with col2:
        st.subheader("Akcja")
        if st.button("🔨 Wytwórz i Odejmij z Magazynu", type="primary"):
            current_nick = st.session_state["user"]["player_name"]

            missing = {}
            for req_item, req_qty in raw_reqs.items():
                current_stock = inventory.get(req_item, 0)
                if current_stock < req_qty:
                    missing[req_item] = req_qty - current_stock

            if missing:
                st.error(f"❌ Brak surowców w magazynie! Brakuje: {missing}")
            else:
                for req_item, req_qty in raw_reqs.items():
                    new_qty = inventory.get(req_item, 0) - req_qty
                    update_item_qty(req_item, new_qty)
                    log_action(
                        current_nick, "Zużycie (Crafting)", req_item, req_qty
                    )

                current_item_qty = inventory.get(target_item, 0)
                update_item_qty(target_item, current_item_qty + craft_amount)
                log_action(
                    current_nick,
                    "Wytworzenie (Crafting)",
                    target_item,
                    craft_amount,
                )

                st.success(
                    f"✅ Wytworzono {craft_amount}x {target_item}! Zarejestrowano dla gracza {current_nick}."
                )
                st.rerun()

# --- ZAKŁADKA 3: DOSTAWA / ZUŻYCIE ---
with tabs[2]:
    st.header("Manualna Aktualizacja Magazynu")

    all_items = sorted(list(set(list(inventory.keys()) + list(recipes.keys()))))

    col_add, col_item, col_qty = st.columns(3)
    with col_add:
        action_type = st.radio("Typ operacji:", ["Dostawa (+)", "Zużycie (-)"])
    with col_item:
        item_to_update = st.selectbox("Przedmiot:", all_items)
    with col_qty:
        update_qty = st.number_input("Ilość:", min_value=1, value=10, step=1)

    if st.button("Zapisz Zmianę w Magazynie"):
        current_nick = st.session_state["user"]["player_name"]
        current_qty = inventory.get(item_to_update, 0)

        if action_type == "Dostawa (+)":
            new_qty = current_qty + update_qty
            update_item_qty(item_to_update, new_qty)
            log_action(current_nick, "Dostawa (+)", item_to_update, update_qty)
            st.success(
                f"Zapisano w chmurze: +{update_qty}x {item_to_update} (Gracz: {current_nick})."
            )
        else:
            if current_qty < update_qty:
                st.warning("Nie można odjąć więcej niż znajduje się w skrzyni!")
            else:
                new_qty = current_qty - update_qty
                update_item_qty(item_to_update, new_qty)
                log_action(
                    current_nick, "Zużycie (-)", item_to_update, update_qty
                )
                st.info(
                    f"Zapisano w chmurze: -{update_qty}x {item_to_update} (Gracz: {current_nick})."
                )
        st.rerun()

# --- ZAKŁADKA 4: DZIENNIK I STATYSTYKI ---
with tabs[3]:
    st.header("📜 Dziennik Zdarzeń i Statystyki Graczy")

    raw_logs = get_logs_from_db()

    if not raw_logs:
        st.info("Brak zarejestrowanych akcji w bazie danych.")
    else:
        df_logs = pd.DataFrame(raw_logs)
        df_logs["created_at"] = pd.to_datetime(df_logs["created_at"])

        col_time, col_player_filter = st.columns(2)
        with col_time:
            time_frame = st.selectbox(
                "🗓️ Wybierz okres czasu:",
                [
                    "Ostatnie 24h",
                    "Ostatnie 7 dni",
                    "Ostatni miesiąc (30 dni)",
                    "Wszystko",
                ],
            )

        now = pd.Timestamp.now(tz="UTC")
        if time_frame == "Ostatnie 24h":
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=1))
            ]
        elif time_frame == "Ostatnie 7 dni":
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=7))
            ]
        elif time_frame == "Ostatni miesiąc (30 dni)":
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=30))
            ]
        else:
            df_filtered = df_logs.copy()

        with col_player_filter:
            all_players = ["Wszyscy Gracze"] + sorted(
                list(df_logs["player_name"].unique())
            )
            selected_player = st.selectbox(
                "👤 Filtruj według gracza:", all_players
            )

        if selected_player != "Wszyscy Gracze":
            df_filtered = df_filtered[
                df_filtered["player_name"] == selected_player
            ]

        df_display = df_filtered.copy()
        if not df_display.empty:
            df_display["created_at"] = df_display["created_at"].dt.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            df_display = df_display.rename(
                columns={
                    "created_at": "Data i Godzina",
                    "player_name": "Gracz",
                    "action_type": "Typ Akcji",
                    "item_name": "Przedmiot",
                    "quantity": "Ilość",
                }
            )

            st.subheader("🕒 Historia Operacji")
            st.dataframe(
                df_display[
                    [
                        "Data i Godzina",
                        "Gracz",
                        "Typ Akcji",
                        "Przedmiot",
                        "Ilość",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )

            st.divider()

            st.subheader("📊 Podsumowanie Aktywności Graczy")

            col_stat1, col_stat2 = st.columns(2)

            with col_stat1:
                st.markdown("### 🟢 Łącznie Dostarczono Surowców (Dostawa +)")
                df_delivered = df_filtered[
                    df_filtered["action_type"] == "Dostawa (+)"
                ]
                if not df_delivered.empty:
                    summary_del = (
                        df_delivered.groupby(["player_name", "item_name"])[
                            "quantity"
                        ]
                        .sum()
                        .reset_index()
                    )
                    summary_del.columns = [
                        "Gracz",
                        "Surowiec / Przedmiot",
                        "Suma Dostarczona",
                    ]
                    st.dataframe(
                        summary_del, width="stretch", hide_index=True
                    )
                else:
                    st.write("Brak dostaw w tym okresie.")

            with col_stat2:
                st.markdown(
                    "### 🔴 Łącznie Zużyto / Pobrano (Zużycie & Crafting)"
                )
                df_used = df_filtered[
                    df_filtered["action_type"].isin(
                        ["Zużycie (-)", "Zużycie (Crafting)"]
                    )
                ]
                if not df_used.empty:
                    summary_used = (
                        df_used.groupby(["player_name", "item_name"])[
                            "quantity"
                        ]
                        .sum()
                        .reset_index()
                    )
                    summary_used.columns = [
                        "Gracz",
                        "Surowiec / Przedmiot",
                        "Suma Zużyta",
                    ]
                    st.dataframe(summary_used, width="stretch", hide_index=True)
                else:
                    st.write("Brak zużycia surowców w tym okresie.")
        else:
            st.warning("Brak wpisów spełniających wybrane kryteria filtrów.")

# --- ZAKŁADKA 5: PANEL ZARZĄDZANIA (MODERATORZY I ADMIN) ---
if can_manage:
    with tabs[4]:
        st.header("🛡️ Panel Zarządzania Klanem")

        # 1. OCZEKUJĄCE REJESTRACJE (Dostępne dla Moderatorów i Admina)
        st.subheader("⏳ Oczekujące Konta na Akceptację")
        pending_players = [p for p in players_list if not p["is_approved"]]

        if pending_players:
            for p in pending_players:
                c1, c2, c3 = st.columns([3, 1, 1])
                info_str = f"👤 **{p['player_name']}**"
                if is_user_admin:
                    info_str += f" (Hasło: `{p['password']}`)"
                c1.write(info_str)

                if c2.button("✅ Zatwierdź", key=f"app_{p['player_name']}"):
                    approve_player(p["player_name"])
                    st.success(f"Zatwierdzono gracza {p['player_name']}!")
                    st.rerun()
                if c3.button("❌ Odrzuć", key=f"rej_{p['player_name']}"):
                    delete_player(p["player_name"])
                    st.warning(f"Usunięto wniosek {p['player_name']}.")
                    st.rerun()
        else:
            st.info("Brak oczekujących kont do zatwierdzenia.")

        st.divider()

        # 2. WYRZUCAENIE CZŁONKÓW KLANU (Dostępne dla Moderatorów i Admina)
        st.subheader("🚪 Zarządzanie Członkami (Wyrzucanie z Klanu)")
        approved_players = [p for p in players_list if p["is_approved"]]

        # Podgląd listy graczy
        display_data = []
        for p in approved_players:
            role = (
                "👑 Admin"
                if p["is_admin"]
                else (
                    "⚔️ Moderator"
                    if p.get("is_moderator", False)
                    else "🛡️ Gracz"
                )
            )
            row = {"Nick": p["player_name"], "Ranga": role}
            if is_user_admin:
                row["Hasło"] = p["password"]
            display_data.append(row)

        st.dataframe(
            pd.DataFrame(display_data), width="stretch", hide_index=True
        )

        # Wyrzucanie gracza
        st.markdown("### 🚫 Wyrzuć Gracza z Klanu")
        kickable_players = []
        for p in approved_players:
            # Nie można wyrzucić samego siebie
            if p["player_name"] == current_user["player_name"]:
                continue
            # Moderator nie może wyrzucić Admina ani innego Moderatora
            if not is_user_admin and (
                p["is_admin"] or p.get("is_moderator", False)
            ):
                continue
            kickable_players.append(p["player_name"])

        if kickable_players:
            col_kick_sel, col_kick_btn = st.columns([3, 1])
            with col_kick_sel:
                player_to_kick = st.selectbox(
                    "Wybierz osobę do usunięcia:", kickable_players
                )
            with col_kick_btn:
                st.write("")
                st.write("")
                if st.button("🔴 Usunąć z Klanu", type="primary"):
                    delete_player(player_to_kick)
                    st.success(f"Usunięto gracza {player_to_kick} z klanu!")
                    st.rerun()
        else:
            st.caption("Brak graczy możliwych do usunięcia.")

        # 3. TYLKO DLA ADMINA: ZARZĄDZANIE RANGAMI I HASŁAMI
        if is_user_admin:
            st.divider()
            st.header("👑 Sekcja Lidera (Tylko Admin)")

            col_admin_left, col_admin_right = st.columns(2)

            with col_admin_left:
                st.subheader("⚔️ Nadawanie Rangi Moderatora")
                mod_candidates = [
                    p["player_name"]
                    for p in approved_players
                    if not p["is_admin"]
                ]
                if mod_candidates:
                    selected_mod_user = st.selectbox(
                        "Wybierz Gracza do zmiany roli:", mod_candidates
                    )
                    current_mod_status = players_dict[selected_mod_user].get(
                        "is_moderator", False
                    )

                    new_status = st.checkbox(
                        "Ranga Moderatora", value=current_mod_status
                    )

                    if st.button("Zapisz Rangę"):
                        update_player_mod_status(selected_mod_user, new_status)
                        st.success(
                            f"Zaktualizowano rangę dla {selected_mod_user}!"
                        )
                        st.rerun()

            with col_admin_right:
                st.subheader("🔑 Reset Hasła Gracza")
                user_to_reset = st.selectbox(
                    "Wybierz Gracza:",
                    [p["player_name"] for p in approved_players],
                )
                new_pass_val = st.text_input("Nowe Hasło:", type="password")
                if st.button("Ustaw Nowe Hasło"):
                    if new_pass_val.strip():
                        update_player_password(
                            user_to_reset, new_pass_val.strip()
                        )
                        st.success(f"Zmieniono hasło dla {user_to_reset}!")
                        st.rerun()
                    else:
                        st.warning("Wpisz nowe hasło!")
