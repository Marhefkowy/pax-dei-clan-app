import math
import pandas as pd
import streamlit as st
from supabase import Client, create_client

# Konfiguracja strony Streamlit
st.set_page_config(
    page_title="Pax Dei — Clan Vault Manager", page_icon="⚔️", layout="wide"
)

# 1. POŁĄCZENIE Z BAZĄ DANYCH SUPABASE
SUPABASE_URL = "https://fnrqotolhpxqfwlkxjnp.supabase.co"
SUPABASE_KEY = "sb_publishable_1HDQ3w5Anaym6ornNZZSaw_UO4QakqV"


@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()

# System tłumaczeń (English default)
TRANSLATIONS = {
    "English": {
        "title": "⚔️ Pax Dei — Clan Vault Manager",
        "select_lang": "🌐 Language / Język",
        "login_section": "🔐 User Authentication",
        "select_action": "Choose action:",
        "login": "Login",
        "register": "Register",
        "select_nick": "Select your Nick:",
        "password": "Password:",
        "login_btn": "Log In",
        "register_btn": "Create Account",
        "game_nick": "In-Game Nick:",
        "create_pass": "Create Password:",
        "logged_as": "Logged in as:",
        "logout": "🚪 Log Out",
        "select_nick_warning": "Please select your nick!",
        "wrong_pass": "Incorrect password!",
        "nick_taken": "This nick is already registered!",
        "reg_success": "Account created! Pending approval from Admin/Moderator.",
        "not_logged_warn": "👈 Please log in or register in the sidebar to access the clan vault.",
        "tab_inventory": "📦 Vault Inventory",
        "tab_crafting": "🔨 Crafting System",
        "tab_manage_inv": "➕ Deposit / Withdraw",
        "tab_logs": "📜 Logs & Analytics",
        "tab_admin": "🛡️ Admin Panel",
        "cat_filter": "📁 Filter by Category:",
        "all_cats": "All Categories",
        "search_label": "🔍 Search item:",
        "refresh_btn": "🔄 Refresh Inventory",
        "no_items": "No items found in the vault.",
        "col_item": "Item / Resource",
        "col_qty": "Quantity",
        "col_cat": "Category",
        "craft_target": "Select item to craft:",
        "craft_qty": "How many units to craft?",
        "raw_reqs": "Required base resources (Vault check):",
        "craft_btn": "🔨 Craft & Deduct Resources",
        "missing_res": "❌ Insufficient resources! Missing:",
        "craft_success": "✅ Successfully crafted",
        "op_type": "Operation Type:",
        "deposit": "Deposit (+)",
        "withdraw": "Withdraw (-)",
        "item_label": "Item:",
        "new_item_option": "➕ Other (New Item)",
        "new_item_placeholder": "Enter new item name with emoji:",
        "save_change": "Save Vault Change",
        "dep_success": "Saved to cloud: +",
        "with_warning": "Cannot withdraw more than available in the chest!",
        "with_success": "Saved to cloud: -",
        "logs_header": "📜 Event History & Player Analytics",
        "time_frame": "🗓️ Select Time Frame:",
        "tf_24h": "Last 24 Hours",
        "tf_7d": "Last 7 Days",
        "tf_30d": "Last 30 Days",
        "tf_all": "All Time",
        "filter_player": "👤 Filter by Player:",
        "all_players": "All Players",
        "history_title": "🕒 Action History",
        "col_time": "Date & Time",
        "col_player": "Player",
        "col_action": "Action Type",
        "col_del_summary": "🟢 Total Resources Delivered (Deposit +)",
        "col_used_summary": "🔴 Total Resources Used (Withdraw & Crafting)",
        "pending_title": "⏳ Pending Account Approvals",
        "approve": "✅ Approve",
        "reject": "❌ Reject",
        "no_pending": "No pending accounts for approval.",
        "members_title": "🚪 Member Management",
        "kick_player": "🚫 Kick Player from Clan",
        "kick_btn": "🔴 Remove from Clan",
        "leader_section": "👑 Leader Section (Admin Only)",
        "mod_grant": "⚔️ Moderator Role Assignment",
        "mod_checkbox": "Moderator Role",
        "save_role": "Save Role",
        "reset_pass": "🔑 Reset Player Password",
        "new_pass_label": "New Password:",
        "set_pass_btn": "Set New Password",
    },
    "Polski": {
        "title": "⚔️ Pax Dei — Klanowy Zarządca Magazynu",
        "select_lang": "🌐 Język / Language",
        "login_section": "🔐 Logowanie Gracza",
        "select_action": "Wybierz akcję:",
        "login": "Logowanie",
        "register": "Rejestracja",
        "select_nick": "Wybierz swój Nick:",
        "password": "Hasło:",
        "login_btn": "Zaloguj się",
        "register_btn": "Stwórz Konto",
        "game_nick": "Twój Nick z gry:",
        "create_pass": "Ustal swoje Hasło:",
        "logged_as": "Zalogowany jako:",
        "logout": "🚪 Wyloguj się",
        "select_nick_warning": "Wybierz swój nick!",
        "wrong_pass": "Błędne hasło!",
        "nick_taken": "Ten Nick jest już zajęty!",
        "reg_success": "Konto utworzone! Oczekuje na akceptację przez Moderatora/Admina.",
        "not_logged_warn": "👈 Zaloguj się lub zarejestruj w panelu po lewej stronie, aby uzyskać dostęp do magazynu.",
        "tab_inventory": "📦 Stan Magazynu",
        "tab_crafting": "🔨 Rzemiosło (Crafting)",
        "tab_manage_inv": "➕ Dostawa / Zużycie",
        "tab_logs": "📜 Dziennik i Statystyki",
        "tab_admin": "🛡️ Panel Zarządzania",
        "cat_filter": "📁 Filtruj według Kategorii:",
        "all_cats": "Wszystkie Kategorie",
        "search_label": "🔍 Szukaj przedmiotu:",
        "refresh_btn": "🔄 Odśwież stany z bazy",
        "no_items": "Brak przedmiotów w magazynie.",
        "col_item": "Przedmiot / Surowiec",
        "col_qty": "Ilość",
        "col_cat": "Kategoria",
        "craft_target": "Wybierz przedmiot do wytworzenia:",
        "craft_qty": "Ile sztuk chcesz wytworzyć?",
        "raw_reqs": "Wymagane surowce bazowe (z magazynu):",
        "craft_btn": "🔨 Wytwórz i Odejmij z Magazynu",
        "missing_res": "❌ Brak surowców! Brakuje:",
        "craft_success": "✅ Pomyślnie wytworzono",
        "op_type": "Typ operacji:",
        "deposit": "Dostawa (+)",
        "withdraw": "Zużycie (-)",
        "item_label": "Przedmiot:",
        "new_item_option": "➕ Inny (nowy)",
        "new_item_placeholder": "Wpisz nazwę nowego przedmiotu z emotikoną:",
        "save_change": "Zapisz Zmianę w Magazynie",
        "dep_success": "Zapisano w chmurze: +",
        "with_warning": "Nie można odjąć więcej niż znajduje się w skrzyni!",
        "with_success": "Zapisano w chmurze: -",
        "logs_header": "📜 Dziennik Zdarzeń i Statystyki Graczy",
        "time_frame": "🗓️ Wybierz okres czasu:",
        "tf_24h": "Ostatnie 24h",
        "tf_7d": "Ostatnie 7 dni",
        "tf_30d": "Ostatni miesiąc (30 dni)",
        "tf_all": "Wszystko",
        "filter_player": "👤 Filtruj według gracza:",
        "all_players": "Wszyscy Gracze",
        "history_title": "🕒 Historia Operacji",
        "col_time": "Data i Godzina",
        "col_player": "Gracz",
        "col_action": "Typ Akcji",
        "col_del_summary": "🟢 Łącznie Dostarczono Surowców (Dostawa +)",
        "col_used_summary": "🔴 Łącznie Zużyto / Pobrano (Zużycie & Crafting)",
        "pending_title": "⏳ Oczekujące Konta na Akceptację",
        "approve": "✅ Zatwierdź",
        "reject": "❌ Odrzuć",
        "no_pending": "Brak oczekujących kont do zatwierdzenia.",
        "members_title": "🚪 Zarządzanie Członkami",
        "kick_player": "🚫 Wyrzuć Gracza z Klanu",
        "kick_btn": "🔴 Usunąć z Klanu",
        "leader_section": "👑 Sekcja Lidera (Tylko Admin)",
        "mod_grant": "⚔️ Nadawanie Rangi Moderatora",
        "mod_checkbox": "Ranga Moderatora",
        "save_role": "Zapisz Rangę",
        "reset_pass": "🔑 Reset Hasła Gracza",
        "new_pass_label": "Nowe Hasło:",
        "set_pass_btn": "Ustaw Nowe Hasło",
    },
}

# 2. SELEKCJA JĘZYKA (Panel Boczny - Domyślnie English)
st.sidebar.title("⚙️ Settings")
lang_choice = st.sidebar.selectbox(
    "🌐 Language / Język", ["English", "Polski"], index=0
)
L = TRANSLATIONS[lang_choice]

# CATEGORIES LIST MATCHING DATABASE CATEGORIES EXACTLY
CATEGORIES = [
    "⚔️ 1. Weapons (T2-T4)",
    "⛏️ 2. Tools & Bows (T2-T4)",
    "🛡️ 3. Heavy Armor",
    "🛡️ 4. Medium Armor",
    "🛡️ 5. Light Armor",
    "🔩 6. Metals & Crafting Components",
    "🦣 7. Leather, Cloth & Wood",
    "🍺 8. Food, Drinks & Ingredients",
    "🧪 9. Alchemy & Herbs",
    "📦 10. Other (Jewelry, Clothing, Building)",
]


# --- FUNKCJE BAZODANOWE SUPABASE ---
def get_inventory_from_db():
    res = (
        supabase.table("inventory")
        .select("*")
        .order("sort_order", desc=False)
        .execute()
    )
    return {
        row["item_name"]: {
            "quantity": row["quantity"],
            "category": row.get(
                "category", "📦 10. Other (Jewelry, Clothing, Building)"
            ),
            "sort_order": row.get("sort_order", 999),
        }
        for row in res.data
    }


def update_item_qty(
    item_name,
    quantity,
    category="📦 10. Other (Jewelry, Clothing, Building)",
    sort_order=999,
):
    supabase.table("inventory").upsert(
        {
            "item_name": item_name,
            "quantity": quantity,
            "category": category,
            "sort_order": sort_order,
        }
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


# Pobranie danych z bazy
try:
    inventory_data = get_inventory_from_db()
    players_list = get_all_players()
    players_dict = {p["player_name"]: p for p in players_list}
except Exception as e:
    st.error("Error connecting to Supabase database / Błąd z bazą Supabase.")
    st.stop()

inventory_qty_only = {
    item: data["quantity"] for item, data in inventory_data.items()
}

# --- AUTORYZACJA I PROFIL GRACZA ---
st.sidebar.divider()
st.sidebar.title(L["login_section"])

if "user" not in st.session_state:
    st.session_state["user"] = None

if st.session_state["user"] is None:
    mode = st.sidebar.radio(L["select_action"], [L["login"], L["register"]])

    if mode == L["login"]:
        approved_nicks = [
            p["player_name"] for p in players_list if p["is_approved"]
        ]
        login_nick = st.sidebar.selectbox(
            L["select_nick"], ["-- Select --"] + sorted(approved_nicks)
        )
        login_pass = st.sidebar.text_input(L["password"], type="password")

        if st.sidebar.button(L["login_btn"]):
            if login_nick != "-- Select --" and login_nick in players_dict:
                user_data = players_dict[login_nick]
                if user_data["password"] == login_pass:
                    st.session_state["user"] = user_data
                    st.sidebar.success(f"{L['logged_as']} {login_nick}!")
                    st.rerun()
                else:
                    st.sidebar.error(L["wrong_pass"])
            else:
                st.sidebar.warning(L["select_nick_warning"])

    elif mode == L["register"]:
        reg_nick = st.sidebar.text_input(L["game_nick"])
        reg_pass = st.sidebar.text_input(L["create_pass"], type="password")

        if st.sidebar.button(L["register_btn"]):
            if reg_nick.strip() and reg_pass.strip():
                if reg_nick in players_dict:
                    st.sidebar.error(L["nick_taken"])
                else:
                    register_player(reg_nick.strip(), reg_pass.strip())
                    st.sidebar.success(L["reg_success"])
            else:
                st.sidebar.warning("Fill in all fields!")
else:
    current_user = st.session_state["user"]
    role_label = (
        "👑 Admin"
        if current_user["is_admin"]
        else (
            "⚔️ Moderator"
            if current_user.get("is_moderator", False)
            else "🛡️ Player"
        )
    )

    st.sidebar.success(
        f"{L['logged_as']} **{current_user['player_name']}** ({role_label})"
    )

    if st.sidebar.button(L["logout"]):
        st.session_state["user"] = None
        st.rerun()

st.title(L["title"])

if st.session_state["user"] is None:
    st.warning(L["not_logged_warn"])
    st.stop()

# RECEPTURY DLA CRAFTINGU
recipes = {
    "🪓 Steel Chopping Axe IV": {
        "category": "⛏️ 2. Tools & Bows (T2-T4)",
        "sort_order": 50,
        "ingredients": {
            "🪵 Fine Axe Handle": 1,
            "⚙️ Steel Sheet": 1,
            "🔩 Wrought Iron Nails": 10,
        },
        "yield": 1,
    },
    "🪵 Fine Axe Handle": {
        "category": "🔩 6. Metals & Crafting Components",
        "sort_order": 220,
        "ingredients": {"🔩 Bronze Nails": 10},
        "yield": 1,
    },
    "🔩 Bronze Nails": {
        "category": "🔩 6. Metals & Crafting Components",
        "sort_order": 231,
        "ingredients": {"🧱 Bronze Ingot": 2},
        "yield": 100,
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


tab_names = [
    L["tab_inventory"],
    L["tab_crafting"],
    L["tab_manage_inv"],
    L["tab_logs"],
]

is_user_admin = st.session_state["user"]["is_admin"]
is_user_mod = st.session_state["user"].get("is_moderator", False)
can_manage = is_user_admin or is_user_mod

if can_manage:
    tab_names.append(L["tab_admin"])

tabs = st.tabs(tab_names)

# --- ZAKŁADKA 1: STAN MAGAZYNU ---
with tabs[0]:
    st.header(L["tab_inventory"])

    col_filter, col_search = st.columns([2, 2])
    with col_filter:
        selected_cat = st.selectbox(
            L["cat_filter"], [L["all_cats"]] + CATEGORIES
        )
    with col_search:
        search_query = st.text_input(L["search_label"], "")

    inv_list = []
    for item_name, data in inventory_data.items():
        inv_list.append(
            {
                L["col_item"]: item_name,
                L["col_qty"]: data["quantity"],
                L["col_cat"]: data["category"],
                "sort_order": data.get("sort_order", 999),
            }
        )

    df_inv = pd.DataFrame(inv_list)

    if not df_inv.empty:
        df_inv = df_inv.sort_values(by="sort_order", ascending=True)

        if selected_cat != L["all_cats"]:
            df_inv = df_inv[df_inv[L["col_cat"]] == selected_cat]

        if search_query.strip():
            df_inv = df_inv[
                df_inv[L["col_item"]].str.contains(search_query, case=False)
            ]

        st.dataframe(
            df_inv[[L["col_item"], L["col_qty"], L["col_cat"]]],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info(L["no_items"])

    if st.button(L["refresh_btn"]):
        st.rerun()

# --- ZAKŁADKA 2: RZEMIOSŁO ---
with tabs[1]:
    st.header(L["tab_crafting"])

    col1, col2 = st.columns(2)

    with col1:
        target_item = st.selectbox(L["craft_target"], list(recipes.keys()))
        craft_amount = st.number_input(
            L["craft_qty"], min_value=1, value=1, step=1
        )

        raw_reqs = get_raw_requirements(target_item, craft_amount)
        st.subheader(L["raw_reqs"])
        for req_item, req_qty in raw_reqs.items():
            in_stock = inventory_qty_only.get(req_item, 0)
            status_color = "🟢" if in_stock >= req_qty else "🔴"
            st.write(
                f"- {status_color} **{req_item}**: {req_qty} *(Vault: {in_stock})*"
            )

    with col2:
        st.subheader("Action")
        if st.button(L["craft_btn"], type="primary"):
            current_nick = st.session_state["user"]["player_name"]

            missing = {}
            for req_item, req_qty in raw_reqs.items():
                current_stock = inventory_qty_only.get(req_item, 0)
                if current_stock < req_qty:
                    missing[req_item] = req_qty - current_stock

            if missing:
                st.error(f"{L['missing_res']} {missing}")
            else:
                for req_item, req_qty in raw_reqs.items():
                    new_qty = inventory_qty_only.get(req_item, 0) - req_qty
                    item_info = inventory_data.get(req_item, {})
                    item_cat = item_info.get(
                        "category",
                        "📦 10. Other (Jewelry, Clothing, Building)",
                    )
                    item_order = item_info.get("sort_order", 999)

                    update_item_qty(req_item, new_qty, item_cat, item_order)
                    log_action(
                        current_nick, "Zużycie (Crafting)", req_item, req_qty
                    )

                target_recipe = recipes[target_item]
                target_cat = target_recipe.get(
                    "category", "📦 10. Other (Jewelry, Clothing, Building)"
                )
                target_order = target_recipe.get("sort_order", 999)
                current_item_qty = inventory_qty_only.get(target_item, 0)

                update_item_qty(
                    target_item,
                    current_item_qty + craft_amount,
                    target_cat,
                    target_order,
                )
                log_action(
                    current_nick,
                    "Wytworzenie (Crafting)",
                    target_item,
                    craft_amount,
                )

                st.success(
                    f"{L['craft_success']} {craft_amount}x {target_item}!"
                )
                st.rerun()

# --- ZAKŁADKA 3: DOSTAWA / ZUŻYCIE ---
with tabs[2]:
    st.header(L["tab_manage_inv"])

    all_known_items = list(inventory_data.keys())

    col_add, col_item, col_cat, col_qty = st.columns([1.5, 2, 2.5, 1])
    with col_add:
        action_type = st.radio(L["op_type"], [L["deposit"], L["withdraw"]])
    with col_item:
        item_to_update = st.selectbox(
            L["item_label"], all_known_items + [L["new_item_option"]]
        )
        if item_to_update == L["new_item_option"]:
            item_to_update = st.text_input(L["new_item_placeholder"])
    with col_cat:
        default_cat_index = 0
        if item_to_update in inventory_data:
            existing_cat = inventory_data[item_to_update]["category"]
            if existing_cat in CATEGORIES:
                default_cat_index = CATEGORIES.index(existing_cat)

        item_category = st.selectbox(
            L["col_cat"], CATEGORIES, index=default_cat_index
        )
    with col_qty:
        update_qty = st.number_input(
            L["col_qty"], min_value=1, value=10, step=1
        )

    if st.button(L["save_change"]):
        if not item_to_update.strip():
            st.error("Enter a valid item name!")
        else:
            current_nick = st.session_state["user"]["player_name"]
            current_qty = inventory_qty_only.get(item_to_update, 0)
            existing_order = inventory_data.get(item_to_update, {}).get(
                "sort_order", 999
            )

            if action_type == L["deposit"]:
                new_qty = current_qty + update_qty
                update_item_qty(
                    item_to_update, new_qty, item_category, existing_order
                )
                log_action(
                    current_nick, "Dostawa (+)", item_to_update, update_qty
                )
                st.success(f"{L['dep_success']} {update_qty}x {item_to_update}.")
            else:
                if current_qty < update_qty:
                    st.warning(L["with_warning"])
                else:
                    new_qty = current_qty - update_qty
                    update_item_qty(
                        item_to_update, new_qty, item_category, existing_order
                    )
                    log_action(
                        current_nick, "Zużycie (-)", item_to_update, update_qty
                    )
                    st.info(
                        f"{L['with_success']} {update_qty}x {item_to_update}."
                    )
            st.rerun()

# --- ZAKŁADKA 4: DZIENNIK I STATYSTYKI ---
with tabs[3]:
    st.header(L["logs_header"])

    raw_logs = get_logs_from_db()

    if not raw_logs:
        st.info("No activity logs found.")
    else:
        df_logs = pd.DataFrame(raw_logs)
        df_logs["created_at"] = pd.to_datetime(df_logs["created_at"])

        col_time, col_player_filter = st.columns(2)
        with col_time:
            time_frame = st.selectbox(
                L["time_frame"],
                [L["tf_24h"], L["tf_7d"], L["tf_30d"], L["tf_all"]],
            )

        now = pd.Timestamp.now(tz="UTC")
        if time_frame == L["tf_24h"]:
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=1))
            ]
        elif time_frame == L["tf_7d"]:
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=7))
            ]
        elif time_frame == L["tf_30d"]:
            df_filtered = df_logs[
                df_logs["created_at"] >= (now - pd.Timedelta(days=30))
            ]
        else:
            df_filtered = df_logs.copy()

        with col_player_filter:
            all_players = [L["all_players"]] + sorted(
                list(df_logs["player_name"].unique())
            )
            selected_player = st.selectbox(L["filter_player"], all_players)

        if selected_player != L["all_players"]:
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
                    "created_at": L["col_time"],
                    "player_name": L["col_player"],
                    "action_type": L["col_action"],
                    "item_name": L["col_item"],
                    "quantity": L["col_qty"],
                }
            )

            st.subheader(L["history_title"])
            st.dataframe(
                df_display[
                    [
                        L["col_time"],
                        L["col_player"],
                        L["col_action"],
                        L["col_item"],
                        L["col_qty"],
                    ]
                ],
                width="stretch",
                hide_index=True,
            )

            st.divider()

            col_stat1, col_stat2 = st.columns(2)

            with col_stat1:
                st.markdown(f"### {L['col_del_summary']}")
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
                        L["col_player"],
                        L["col_item"],
                        L["col_qty"],
                    ]
                    st.dataframe(
                        summary_del, width="stretch", hide_index=True
                    )
                else:
                    st.write("No deposits recorded.")

            with col_stat2:
                st.markdown(f"### {L['col_used_summary']}")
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
                        L["col_player"],
                        L["col_item"],
                        L["col_qty"],
                    ]
                    st.dataframe(summary_used, width="stretch", hide_index=True)
                else:
                    st.write("No usage recorded.")
        else:
            st.warning("No log entries match the selected filters.")

# --- ZAKŁADKA 5: PANEL ZARZĄDZANIA ---
if can_manage:
    with tabs[4]:
        st.header(L["tab_admin"])

        st.subheader(L["pending_title"])
        pending_players = [p for p in players_list if not p["is_approved"]]

        if pending_players:
            for p in pending_players:
                c1, c2, c3 = st.columns([3, 1, 1])
                info_str = f"👤 **{p['player_name']}**"
                if is_user_admin:
                    info_str += f" ({L['password']} `{p['password']}`)"
                c1.write(info_str)

                if c2.button(L["approve"], key=f"app_{p['player_name']}"):
                    approve_player(p["player_name"])
                    st.success(f"Approved {p['player_name']}!")
                    st.rerun()
                if c3.button(L["reject"], key=f"rej_{p['player_name']}"):
                    delete_player(p["player_name"])
                    st.warning(f"Rejected {p['player_name']}.")
                    st.rerun()
        else:
            st.info(L["no_pending"])

        st.divider()

        st.subheader(L["members_title"])
        approved_players = [p for p in players_list if p["is_approved"]]

        display_data = []
        for p in approved_players:
            role = (
                "👑 Admin"
                if p["is_admin"]
                else (
                    "⚔️ Moderator"
                    if p.get("is_moderator", False)
                    else "🛡️ Player"
                )
            )
            row = {"Nick": p["player_name"], "Role / Ranga": role}
            if is_user_admin:
                row["Password / Hasło"] = p["password"]
            display_data.append(row)

        st.dataframe(
            pd.DataFrame(display_data), width="stretch", hide_index=True
        )

        st.markdown(f"### {L['kick_player']}")
        kickable_players = []
        for p in approved_players:
            if p["player_name"] == current_user["player_name"]:
                continue
            if not is_user_admin and (
                p["is_admin"] or p.get("is_moderator", False)
            ):
                continue
            kickable_players.append(p["player_name"])

        if kickable_players:
            col_kick_sel, col_kick_btn = st.columns([3, 1])
            with col_kick_sel:
                player_to_kick = st.selectbox(
                    L["kick_player"], kickable_players
                )
            with col_kick_btn:
                st.write("")
                st.write("")
                if st.button(L["kick_btn"], type="primary"):
                    delete_player(player_to_kick)
                    st.success(f"Removed {player_to_kick}!")
                    st.rerun()

        if is_user_admin:
            st.divider()
            st.header(L["leader_section"])

            col_admin_left, col_admin_right = st.columns(2)

            with col_admin_left:
                st.subheader(L["mod_grant"])
                mod_candidates = [
                    p["player_name"]
                    for p in approved_players
                    if not p["is_admin"]
                ]
                if mod_candidates:
                    selected_mod_user = st.selectbox(
                        "Select Player:", mod_candidates
                    )
                    current_mod_status = players_dict[selected_mod_user].get(
                        "is_moderator", False
                    )

                    new_status = st.checkbox(
                        L["mod_checkbox"], value=current_mod_status
                    )

                    if st.button(L["save_role"]):
                        update_player_mod_status(selected_mod_user, new_status)
                        st.success(f"Updated role for {selected_mod_user}!")
                        st.rerun()

            with col_admin_right:
                st.subheader(L["reset_pass"])
                user_to_reset = st.selectbox(
                    "Select Player:",
                    [p["player_name"] for p in approved_players],
                )
                new_pass_val = st.text_input(
                    L["new_pass_label"], type="password"
                )
                if st.button(L["set_pass_btn"]):
                    if new_pass_val.strip():
                        update_player_password(
                            user_to_reset, new_pass_val.strip()
                        )
                        st.success(
                            f"Changed password for {user_to_reset}!"
                        )
                        st.rerun()
