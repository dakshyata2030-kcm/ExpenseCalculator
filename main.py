import csv
import json
import os
from datetime import date, datetime
from pathlib import Path

import flet as ft

#the data and reports folders
BASE_DIR = Path(__file__).parent
STORAGE_DIR = Path(os.getenv("FLET_APP_STORAGE_DATA") or BASE_DIR)
DATA_FILE = STORAGE_DIR / "data" / "expenses.json"
CSV_FILE = STORAGE_DIR / "reports" / "expenses_export.csv"

# Currency symbol -> label shown in the dropdown
CURRENCIES = {
    "$": "$ - US Dollar",
    "Rs.": "Rs. - Nepali Rupee",
    "INR ": "INR - Indian Rupee",
    "€ ": "€ - Euro",
    "£ ": "£ - British Pound",
    "JP¥ ": "JP¥ - Japanese Yen",
}

# Category name and icons
CATEGORIES = {
    "Food": ft.Icons.RESTAURANT,
    "Transport": ft.Icons.DIRECTIONS_BUS,
    "Shopping": ft.Icons.SHOPPING_BAG,
    "Bills": ft.Icons.RECEIPT_LONG,
    "Fun": ft.Icons.MOVIE,
    "Other": ft.Icons.MORE_HORIZ,
}

SEED_COLOR = "#800020"                 # burgundy: Flet builds the theme from this
MAIN_COLOR = ft.Colors.PRIMARY         # changes automatically between light and dark mode
LIGHT_COLOR = "#F5F0E6"                # cream page background (light mode)
DARK_COLOR = "#1F1517"                 # dark page background (dark mode)


#JSON: load and save the app's data
def load_data():
    """Read data/expenses.json. If it doesn't exist yet, start empty."""
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            data.setdefault("currency", "$")
            data.setdefault("theme", "light")  
            data.setdefault("user", {}) 
            return data
        except json.JSONDecodeError:
            pass
    return {"budget": 0, "currency": "$", "theme": "light", "user": {}, "expenses": []}  


def save_data(data):
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


#CSV: export for Excel / Google Sheets
def export_csv(expenses):
    CSV_FILE.parent.mkdir(exist_ok=True)
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "category", "amount", "note"])
        writer.writeheader()
        writer.writerows(expenses)
    return CSV_FILE


#Small design helpers
def card(content, expand=False):
    """A white rounded box with a soft shadow."""
    return ft.Container(
        content=content,
        expand=expand,                 # new
        bgcolor=ft.Colors.SURFACE,
        border_radius=15,
        padding=12,
        shadow=ft.BoxShadow(
            blur_radius=8,
            color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK),
            offset=ft.Offset(0, 2),
        ),
    )

def title(icon, text):
    """A section heading with an icon."""
    return ft.Row([
        ft.Icon(icon, color=MAIN_COLOR, size=30),
        ft.Text(text, size=24, weight=ft.FontWeight.BOLD),
    ])


def main(page: ft.Page):
    page.fonts = {
    "Playfair Display": "PlayfairDisplay-Bold.ttf",
}
    page.title = "Expense Tracker"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = LIGHT_COLOR
    page.padding = 0

    data = load_data()
    page.theme = ft.Theme(color_scheme_seed=SEED_COLOR)
    page.dark_theme = ft.Theme(color_scheme_seed=SEED_COLOR)
    if data["theme"] == "dark":
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = DARK_COLOR
    else:
        page.theme_mode = ft.ThemeMode.LIGHT
        page.bgcolor = LIGHT_COLOR
    expenses = data["expenses"]  # list of {"date", "category", "amount", "note"}

    # ---------- Widgets ----------
    amount_field = ft.TextField(
        label="Amount", expand=True, prefix_icon=ft.Icons.PAYMENTS, border_color=MAIN_COLOR,
    )
    date_field = ft.TextField(
        label="Date (YYYY-MM-DD)", value=date.today().isoformat(),
        prefix_icon=ft.Icons.CALENDAR_MONTH, border_color=MAIN_COLOR,
    )
    category_dropdown = ft.Dropdown(
        label="Category", value="Food", expand=True,
        options=[ft.DropdownOption(key=c, text=c) for c in CATEGORIES],
    )
    note_field = ft.TextField(
        label="Note (optional)", prefix_icon=ft.Icons.EDIT_NOTE, border_color=MAIN_COLOR,
    )
    add_status = ft.Text(weight=ft.FontWeight.BOLD)

    expenses_list = ft.Column(spacing=8)
    export_status = ft.Text()

    total_text = ft.Text(size=22, weight=ft.FontWeight.BOLD, color=MAIN_COLOR)
    category_column = ft.Column(spacing=10)

    budget_field = ft.TextField(
        label="Monthly budget", value=str(data.get("budget", 0)), width=200,
        prefix_icon=ft.Icons.SAVINGS, border_color=MAIN_COLOR,
    )
    currency_dropdown = ft.Dropdown(
        label="Currency", value=data["currency"], width=250,
        options=[ft.DropdownOption(key=k, text=v) for k, v in CURRENCIES.items()],
    )
    budget_status = ft.Text(weight=ft.FontWeight.BOLD)
    budget_info = ft.Text(size=16)
    budget_bar = ft.ProgressBar(value=0, height=14, color=ft.Colors.GREEN, bgcolor=ft.Colors.GREY_300)
    budget_message = ft.Text(weight=ft.FontWeight.BOLD)

    saved_user = data["user"]

    def user_summary():
        parts = [saved_user.get("profession", ""), saved_user.get("city", "")]
        return "  |  ".join(p for p in parts if p)

    user_heading = ft.Text(saved_user.get("name") or "Your profile", size=22, weight=ft.FontWeight.BOLD)
    user_subtitle = ft.Text(user_summary(), color=ft.Colors.GREY_600)

    user_name = ft.TextField(
        label="Full name", value=saved_user.get("name", ""),
        prefix_icon=ft.Icons.PERSON, border_color=MAIN_COLOR,
    )
    user_phone = ft.TextField(
        label="Phone number", value=saved_user.get("phone", ""),
        prefix_icon=ft.Icons.PHONE, keyboard_type=ft.KeyboardType.PHONE, border_color=MAIN_COLOR,
    )
    user_email = ft.TextField(
        label="Email", value=saved_user.get("email", ""),
        prefix_icon=ft.Icons.EMAIL, border_color=MAIN_COLOR,
    )
    user_city = ft.TextField(
        label="Where do you live?", value=saved_user.get("city", ""),
        prefix_icon=ft.Icons.LOCATION_ON, border_color=MAIN_COLOR,
    )
    user_profession = ft.TextField(
        label="Profession", value=saved_user.get("profession", ""),
        prefix_icon=ft.Icons.WORK, border_color=MAIN_COLOR,
    )
    user_status = ft.Text(weight=ft.FontWeight.BOLD)

    # ---------- Helpers ----------
    def say(control, message, good=True):
        control.value = message
        control.color = ft.Colors.GREEN if good else ft.Colors.RED
        page.update()

    def money(amount):
        return f"{data['currency']}{amount:.2f}"

    def this_month_total():
        month = date.today().strftime("%Y-%m")
        return sum(x["amount"] for x in expenses if x["date"].startswith(month))

    # ---------- Update the screen ----------
    def refresh():
        # Expenses tab (newest first, but keep the real index for deleting)
        expenses_list.controls.clear()
        if not expenses:
            expenses_list.controls.append(
                ft.Row([
                    ft.Icon(ft.Icons.INBOX, color=ft.Colors.GREY),
                    ft.Text("No expenses yet", color=ft.Colors.GREY),
                ])
            )
        newest_first = sorted(enumerate(expenses), key=lambda pair: pair[1]["date"], reverse=True)
        for index, item in newest_first:
            expenses_list.controls.append(
                card(ft.Row([
                    ft.Icon(CATEGORIES.get(item["category"], ft.Icons.MORE_HORIZ), color=MAIN_COLOR),
                    ft.Column([
                        ft.Text(item["note"] or item["category"], weight=ft.FontWeight.BOLD),
                        ft.Text(f"{item['date']}  |  {item['category']}", size=12, color=ft.Colors.GREY_600),
                    ], expand=True, spacing=2),
                    ft.Text(money(item["amount"]), weight=ft.FontWeight.BOLD),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=ft.Colors.RED_400,
                        on_click=lambda e, i=index: delete_expense(i),
                    ),
                ]))
            )

        # Summary tab: total and total per category
        total = sum(x["amount"] for x in expenses)
        total_text.value = f"Total spent: {money(total)}"
        category_column.controls.clear()
        for name, icon in CATEGORIES.items():
            spent = sum(x["amount"] for x in expenses if x["category"] == name)
            share = spent / total if total else 0
            category_column.controls.append(
                card(ft.Column([
                    ft.Row([
                        ft.Icon(icon, color=MAIN_COLOR),
                        ft.Text(name, expand=True),
                        ft.Text(f"{money(spent)}  ({share * 100:.0f}%)"),
                    ]),
                    ft.ProgressBar(value=share, color=MAIN_COLOR, bgcolor=ft.Colors.GREY_300),
                ], spacing=6))
            )

        # Budget tab
        budget = data.get("budget", 0)
        spent_now = this_month_total()
        if budget > 0:
            ratio = spent_now / budget
            budget_bar.value = min(ratio, 1)
            budget_info.value = (
                f"Spent this month: {money(spent_now)} of {money(budget)}"
                f"  |  Left: {money(max(budget - spent_now, 0))}"
            )
            if ratio > 1:
                budget_bar.color = ft.Colors.RED
                budget_message.value = "You are over budget!"
                budget_message.color = ft.Colors.RED
            elif ratio > 0.8:
                budget_bar.color = ft.Colors.ORANGE
                budget_message.value = "Careful, you've used over 80% of your budget."
                budget_message.color = ft.Colors.ORANGE
            else:
                budget_bar.color = ft.Colors.GREEN
                budget_message.value = "You're within budget."
                budget_message.color = ft.Colors.GREEN
        else:
            budget_bar.value = 0
            budget_info.value = f"Spent this month: {money(spent_now)}  |  No budget set"
            budget_message.value = ""
        page.update()

    # ---------- Actions ----------
    def add_expense(e):
        try:
            amount = float(amount_field.value)
            if amount <= 0:
                raise ValueError
        except ValueError:
            say(add_status, "Enter a valid amount greater than 0.", good=False)
            return
        try:
            datetime.strptime(date_field.value, "%Y-%m-%d")
        except ValueError:
            say(add_status, "Date must look like 2026-11-23.", good=False)
            return

        expenses.append({
            "date": date_field.value,
            "category": category_dropdown.value,
            "amount": amount,
            "note": note_field.value.strip(),
        })
        save_data(data)  # JSON saved every time something changes

        amount_field.value = ""
        note_field.value = ""
        say(add_status, "Expense added!")
        refresh()

    def delete_expense(index):
        expenses.pop(index)
        save_data(data)
        refresh()

    def set_budget(e):
        try:
            value = float(budget_field.value or 0)
            if value < 0:
                raise ValueError("Budget can't be negative")
            data["budget"] = value
            data["currency"] = currency_dropdown.value or data["currency"]
            save_data(data)
            say(budget_status, "Settings saved!")
            refresh()
        except Exception as err:
            say(budget_status, f"Error: {err}", good=False)

    def save_user(e):
        phone = user_phone.value.strip()
        if any(ch not in "0123456789+-() " for ch in phone):
            say(user_status, "Phone number can only have digits, spaces, + - ( ).", good=False)
            return

        data["user"] = {
            "name": user_name.value.strip(),
            "phone": phone,
            "email": user_email.value.strip(),
            "city": user_city.value.strip(),
            "profession": user_profession.value.strip(),
        }
        saved_user.clear()
        saved_user.update(data["user"])
        save_data(data)

        user_heading.value = saved_user["name"] or "Your profile"
        user_subtitle.value = user_summary()
        say(user_status, "Profile saved!")

    def do_export(e):
        if not expenses:
            say(export_status, "Nothing to export yet.", good=False)
            return
        path = export_csv(expenses)
        say(export_status, f"Exported to: {path}")

    # ---------- Light / dark mode ----------
    def toggle_theme(e):
        if page.theme_mode == ft.ThemeMode.LIGHT:
            page.theme_mode = ft.ThemeMode.DARK
            page.bgcolor = DARK_COLOR
            theme_button.icon = ft.Icons.LIGHT_MODE
            data["theme"] = "dark"
        else:
            page.theme_mode = ft.ThemeMode.LIGHT
            page.bgcolor = LIGHT_COLOR
            theme_button.icon = ft.Icons.DARK_MODE
            data["theme"] = "light"
        save_data(data)
        page.update()

    theme_button = ft.IconButton(
        icon=ft.Icons.LIGHT_MODE if data["theme"] == "dark" else ft.Icons.DARK_MODE,
        icon_color=ft.Colors.ON_PRIMARY,
        tooltip="Switch light / dark mode",
        on_click=toggle_theme,
    )

    # ---------- Header ----------
    header = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=48),  # balances the button on the right
                ft.Row(
                    [
                        ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, color=ft.Colors.ON_PRIMARY, size=32),
                        ft.Text("Expense Tracker", size=28, font_family="Playfair Display", color=ft.Colors.ON_PRIMARY),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    expand=True,
                ),
                theme_button,
            ],
        ),
        bgcolor=MAIN_COLOR,
        padding=15,
    )

    # ---------- Tab 1: Add Expense ----------
    add_tab = ft.Column([
        title(ft.Icons.ADD_CIRCLE, "Add Expense"),
        card(
            ft.Column([
                ft.Row([amount_field, category_dropdown]),
                date_field,
                note_field,
                ft.Button(
                    "Add Expense",
                    icon=ft.Icons.ADD,
                    style=ft.ButtonStyle(bgcolor=MAIN_COLOR, color=ft.Colors.ON_PRIMARY),
                    on_click=add_expense,
                ),
                add_status,
            ], spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            expand=True,
        ),
    ], expand=True)

    # ---------- Tab 2: Expenses ----------
    expenses_tab = ft.Column([
        title(ft.Icons.LIST_ALT, "All Expenses"),
        ft.Button(
            "Export to CSV",
            icon=ft.Icons.FILE_DOWNLOAD,
            style=ft.ButtonStyle(bgcolor=MAIN_COLOR, color=ft.Colors.ON_PRIMARY),   # changed
            on_click=do_export,
        ),
        export_status,
        expenses_list,
    ], scroll=ft.ScrollMode.AUTO)

    # ---------- Tab 3: Summary ----------
    summary_tab = ft.Column([
        title(ft.Icons.PIE_CHART, "Summary"),
        total_text,
        category_column,
    ], scroll=ft.ScrollMode.AUTO)

    # ---------- Tab 4: Budget ----------
    budget_tab = ft.Column([
        title(ft.Icons.SAVINGS, "Budget & Currency"),
        card(ft.Column([
            currency_dropdown,
            budget_field,
    ft.Button(
        "Save Settings",
        icon=ft.Icons.CHECK,
        style=ft.ButtonStyle(bgcolor=MAIN_COLOR, color=ft.Colors.ON_PRIMARY),
        on_click=set_budget,
    ),
            budget_status,
        ], spacing=12)),
        card(ft.Column([budget_info, budget_bar, budget_message], spacing=10)),
    ], scroll=ft.ScrollMode.AUTO)

       # ---------- Tab 5: User ----------
    user_tab = ft.Column([
        title(ft.Icons.PERSON, "User Profile"),
        card(ft.Row([
            ft.Icon(ft.Icons.ACCOUNT_CIRCLE, size=70, color=MAIN_COLOR),
            ft.Column([user_heading, user_subtitle], spacing=2),
        ])),
        card(ft.Column([
            user_name,
            user_phone,
            user_email,
            user_city,
            user_profession,
            ft.Button(
                "Save Profile",
                icon=ft.Icons.SAVE,
                style=ft.ButtonStyle(bgcolor=MAIN_COLOR, color=ft.Colors.ON_PRIMARY),
                on_click=save_user,
            ),
            user_status,
        ], spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)),
    ], scroll=ft.ScrollMode.AUTO)

    # ---------- Put the tabs together ----------
    tabs = ft.Tabs(
        length=5,
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Add", icon=ft.Icons.ADD_CIRCLE),
                        ft.Tab(label="Expenses", icon=ft.Icons.LIST_ALT),
                        ft.Tab(label="Summary", icon=ft.Icons.PIE_CHART),
                        ft.Tab(label="Budget", icon=ft.Icons.SAVINGS),
                        ft.Tab(label="User", icon=ft.Icons.PERSON),
                    ],
                    tab_alignment=ft.TabAlignment.CENTER,
                    indicator_color=MAIN_COLOR,
                    label_color=MAIN_COLOR,
                    unselected_label_color=ft.Colors.GREY_600,
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        ft.Container(add_tab, padding=20, expand=True),
                        ft.Container(expenses_tab, padding=20),
                        ft.Container(summary_tab, padding=20),
                        ft.Container(budget_tab, padding=20),
                        ft.Container(user_tab, padding=20),  
                    ],
                ),
            ],
        ),
    )

    page.add(ft.Column([header, tabs], expand=True, spacing=0))
    refresh()


ft.run(main, assets_dir=str(BASE_DIR / "assets"))