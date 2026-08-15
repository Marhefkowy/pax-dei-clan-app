import math
from datetime import datetime, timedelta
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
    """Zapisuje zdarzenie w dzienniku akcji."""
    clean_nick = (
        player_name.strip()
        if player_name and player_name.strip()
        else "Anonim"
    )
    supabase.table("activity_log").insert(
        {
            "player_name": clean_nick,
            "action_type": action_type,
            "item_name": item_name,
            "quantity": quantity,
        }
    ).execute()


def get_logs_from_db():
    """Pobiera całą historię akcji z bazy."""
    res = (
        supabase.table("activity_log")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return res.data


# Pobranie stanu z bazy
try:
    inventory = get_inventory_from_db()
except Exception as e:
    st.error("Błąd połączenia z bazą Supabase. Sprawdź konfigurację.")
    st.stop()

# --- PANEL BOCZNY (NICK GRACZA) ---
st.sidebar.title("👤 Profil Gracza")
player_nick = st.sidebar.text_input(
    "Wpisz swój Nick / Imię z gry:",
    value=st.session_state.get("player_nick", ""),
    placeholder="np. Aragorn",
)
st.session_state["player_nick"] = player_nick

if not player_nick:
    st.sidebar.warning("⚠️ Wpisz swój nick, aby akcje były przypisane do Ciebie!")

st.title("⚔️ Pax Dei — Klanowy Zarządca Magazynu")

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
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📦 Stan Magazynu",
        "🔨 Rzemiosło (Crafting)",
        "➕ Dostawa / Zużycie",
        "📜 Dziennik i Statystyki",
    ]
)

# --- ZAKŁADKA 1: STAN MAGAZYNU ---
with tab1:
    st.header("Aktualny Stan Skrzyń Klanowych (Live Sync)")

    df_inv = pd.DataFrame(
        list(inventory.items()),
        columns=["Przedmiot / Surowiec", "Ilość w Magazynie"],
    )

    st.dataframe(df_inv, width="stretch", hide_index=True)

    if st.button("🔄 Odśwież stany z bazy"):
        st.rerun()

# --- ZAKŁADKA 2: RZEMIOSŁO ---
with tab2:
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
            current_nick = (
                player_nick.strip() if player_nick.strip() else "Anonim"
            )

            missing = {}
            for req_item, req_qty in raw_reqs.items():
                current_stock = inventory.get(req_item, 0)
                if current_stock < req_qty:
                    missing[req_item] = req_qty - current_stock

            if missing:
                st.error(f"❌ Brak surowców w magazynie! Brakuje: {missing}")
            else:
                # Odejmij surowce i zarejestruj zużycie
                for req_item, req_qty in raw_reqs.items():
                    new_qty = inventory.get(req_item, 0) - req_qty
                    update_item_qty(req_item, new_qty)
                    log_action(
                        current_nick, "Zużycie (Crafting)", req_item, req_qty
                    )

                # Dodaj wytworzony przedmiot i zarejestruj akcję
                current_item_qty = inventory.get(target_item, 0)
                update_item_qty(target_item, current_item_qty + craft_amount)
                log_action(
                    current_nick,
                    "Wytworzenie (Crafting)",
                    target_item,
                    craft_amount,
                )

                st.success(
                    f"✅ Wytworzono {craft_amount}x {target_item}! Zarejestrowano w historii dla gracza {current_nick}."
                )
                st.rerun()

# --- ZAKŁADKA 3: DOSTAWA / ZUŻYCIE ---
with tab3:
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
        current_nick = (
            player_nick.strip() if player_nick.strip() else "Anonim"
        )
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
with tab4:
    st.header("📜 Dziennik Zdarzeń i Statystyki Graczy")

    raw_logs = get_logs_from_db()

    if not raw_logs:
        st.info("Brak zarejestrowanych akcji w bazie danych.")
    else:
        df_logs = pd.DataFrame(raw_logs)
        df_logs["created_at"] = pd.to_datetime(df_logs["created_at"])

        # Filtry czasowe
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

        # Filtrowanie dat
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

        # Sformatowanie daty do czytelnego widoku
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

            # --- STATYSTYKI SUMARYCZNE ---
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
