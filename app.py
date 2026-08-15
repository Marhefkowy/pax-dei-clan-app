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


def get_inventory_from_db():
    res = supabase.table("inventory").select("*").execute()
    return {row["item_name"]: row["quantity"] for row in res.data}


def update_item_qty(item_name, quantity):
    supabase.table("inventory").upsert(
        {"item_name": item_name, "quantity": quantity}
    ).execute()


# Pobranie aktualnego stanu skrzyń z chmury
try:
    inventory = get_inventory_from_db()
except Exception as e:
    st.error(
        "Nie udało się połączyć z bazą Supabase. Upewnij się, że uruchomiłeś zapytanie SQL (przycisk Run) w panelu Supabase."
    )
    st.stop()

st.title("⚔️ Pax Dei — Klanowy Zarządca Magazynu (Chmura)")
st.write(
    "Aplikacja w czasie rzeczywistym zapisuje stany w chmurze i rozbija rzemiosło na surowce bazowe."
)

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
    """Oblicza zapotrzebowanie na surowce bazowe."""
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


# 3. UKŁAD STRONY
tab1, tab2, tab3 = st.tabs(
    ["📦 Stan Magazynu", "🔨 Rzemiosło (Crafting)", "➕ Dostawa / Zużycie"]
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

                current_item_qty = inventory.get(target_item, 0)
                update_item_qty(target_item, current_item_qty + craft_amount)

                st.success(
                    f"✅ Wytworzono {craft_amount}x {target_item}! Baza została zaktualizowana."
                )
                st.rerun()

# --- ZAKŁADKA 3: DOSTAWA / ZUŻYCIE MANUALE ---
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
        current_qty = inventory.get(item_to_update, 0)

        if action_type == "Dostawa (+)":
            new_qty = current_qty + update_qty
            update_item_qty(item_to_update, new_qty)
            st.success(
                f"Zapisano w chmurze: +{update_qty}x {item_to_update}."
            )
        else:
            if current_qty < update_qty:
                st.warning("Nie można odjąć więcej niż znajduje się w skrzyni!")
            else:
                new_qty = current_qty - update_qty
                update_item_qty(item_to_update, new_qty)
                st.info(f"Zapisano w chmurze: -{update_qty}x {item_to_update}.")
        st.rerun()