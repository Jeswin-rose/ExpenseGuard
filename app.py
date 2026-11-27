import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import calendar
from datetime import date, datetime

from database import create_tables
from income import add_income, get_income, update_income, delete_income
from expenses import add_expense, get_expenses, update_expense, delete_expense
from budget import add_budget, get_budgets, delete_budget


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ExpenseGuard",
    page_icon="💰",
    layout="wide"
)

create_tables()


# =====================================================
# 2. BURGUNDY & DUSTY ROSE COLOURS
# =====================================================

DEFAULT_COLOURS = {
    "background": "#E8C5CC",  # Soft Rose
    "sidebar": "#722F4B",     # Burgundy
    "card": "#F7DDE2",        # Blush
    "text": "#A66F80",        # Muted Rose
    "heading": "#722F4B"      # Burgundy
}

# Keep selected colours in session state
if "appearance_colours" not in st.session_state:
    st.session_state.appearance_colours = DEFAULT_COLOURS.copy()

for colour_key, default_colour in DEFAULT_COLOURS.items():
    picker_key = f"picker_{colour_key}"

    if picker_key not in st.session_state:
        st.session_state[picker_key] = default_colour

    st.session_state.appearance_colours[colour_key] = (
        st.session_state[picker_key]
    )


def reset_colour_theme():
    """Restore the original Burgundy and Soft Rose colours."""

    st.session_state.appearance_colours = DEFAULT_COLOURS.copy()

    for colour_key, default_colour in DEFAULT_COLOURS.items():
        st.session_state[f"picker_{colour_key}"] = default_colour


if "currency" not in st.session_state:
    st.session_state.currency = "₹"

if "date_format" not in st.session_state:
    st.session_state.date_format = "DD-MM-YYYY"

if "language" not in st.session_state:
    st.session_state.language = "English"


# =====================================================
# 3. MALAYALAM TRANSLATION
# =====================================================

MALAYALAM = {
    "Dashboard": "ഡാഷ്ബോർഡ്",
    "Income": "വരുമാനം",
    "Expenses": "ചെലവുകൾ",
    "Budgets": "ബജറ്റുകൾ",
    "Analytics & Reports": "വിശകലനങ്ങളും റിപ്പോർട്ടുകളും",
    "Settings": "ക്രമീകരണങ്ങൾ",

    "Navigation": "നാവിഗേഷൻ",
    "Manage your money wisely": "നിങ്ങളുടെ പണം വിവേകത്തോടെ കൈകാര്യം ചെയ്യുക",
    "Your Personal Finance Manager": "നിങ്ങളുടെ വ്യക്തിഗത സാമ്പത്തിക മാനേജർ",

    "Welcome to your personal finance dashboard.": "നിങ്ങളുടെ വ്യക്തിഗത സാമ്പത്തിക ഡാഷ്ബോർഡിലേക്ക് സ്വാഗതം.",
    "Monthly Income": "പ്രതിമാസ വരുമാനം",
    "Monthly Expenses": "പ്രതിമാസ ചെലവുകൾ",
    "Monthly Balance": "പ്രതിമാസ ബാലൻസ്",
    "Recent Transactions": "സമീപകാല ഇടപാടുകൾ",
    "Your transactions will appear here.": "നിങ്ങളുടെ ഇടപാടുകൾ ഇവിടെ കാണിക്കും.",
    "Current Month Budget Overview": "ഈ മാസത്തെ ബജറ്റ് അവലോകനം",
    "No budgets created for this month.": "ഈ മാസത്തേക്ക് ബജറ്റുകൾ സൃഷ്ടിച്ചിട്ടില്ല.",
    "Spent:": "ചെലവായത്:",
    "Budget:": "ബജറ്റ്:",
    "You have exceeded your": "നിങ്ങൾ പരിധി കവിഞ്ഞിരിക്കുന്നു:",
    "budget.": "ബജറ്റ്.",
    "You are close to your": "നിങ്ങൾ അടുത്തെത്തിയിരിക്കുന്നു:",
    "budget limit.": "ബജറ്റ് പരിധി.",

    "Income Management": "വരുമാന നിയന്ത്രണം",
    "Add Income": "വരുമാനം ചേർക്കുക",
    "View Income": "വരുമാനം കാണുക",
    "Edit / Delete Income": "വരുമാനം തിരുത്തുക / നീക്കം ചെയ്യുക",
    "Add New Income": "പുതിയ വരുമാനം ചേർക്കുക",
    "Amount": "തുക",
    "Income Source": "വരുമാന ഉറവിടം",
    "Date": "തീയതി",
    "Example: Salary, Freelance": "ഉദാഹരണം: ശമ്പളം, ഫ്രീലാൻസ്",
    "Add Income": "വരുമാനം ചേർക്കുക",
    "Enter an amount greater than zero.": "പൂജ്യത്തേക്കാൾ കൂടുതലുള്ള തുക നൽകുക.",
    "Please enter an income source.": "വരുമാന ഉറവിടം നൽകുക.",
    "Income added successfully!": "വരുമാനം വിജയകരമായി ചേർത്തു!",
    "All Income Records": "എല്ലാ വരുമാന രേഖകളും",
    "No income records found.": "വരുമാന രേഖകളൊന്നും കണ്ടെത്തിയില്ല.",
    "Download Income CSV": "വരുമാന CSV ഡൗൺലോഡ് ചെയ്യുക",
    "Edit or Delete Income": "വരുമാനം തിരുത്തുക അല്ലെങ്കിൽ നീക്കം ചെയ്യുക",
    "No income records available.": "വരുമാന രേഖകളൊന്നും ലഭ്യമല്ല.",
    "Select income record": "വരുമാന രേഖ തിരഞ്ഞെടുക്കുക",
    "Source": "ഉറവിടം",
    "Update Income": "വരുമാനം പുതുക്കുക",
    "Enter a valid amount and source.": "ശരിയായ തുകയും ഉറവിടവും നൽകുക.",
    "Income updated successfully!": "വരുമാനം വിജയകരമായി പുതുക്കി!",
    "Delete Selected Income": "തിരഞ്ഞെടുത്ത വരുമാനം നീക്കം ചെയ്യുക",
    "Income deleted successfully!": "വരുമാനം വിജയകരമായി നീക്കം ചെയ്തു!",

    "Expense Management": "ചെലവ് നിയന്ത്രണം",
    "Add Expense": "ചെലവ് ചേർക്കുക",
    "View Expenses": "ചെലവുകൾ കാണുക",
    "Edit / Delete Expenses": "ചെലവുകൾ തിരുത്തുക / നീക്കം ചെയ്യുക",
    "Add New Expense": "പുതിയ ചെലവ് ചേർക്കുക",
    "Category": "വിഭാഗം",
    "Food": "ഭക്ഷണം",
    "Travel": "യാത്ര",
    "Shopping": "ഷോപ്പിംഗ്",
    "Education": "വിദ്യാഭ്യാസം",
    "Health": "ആരോഗ്യം",
    "Entertainment": "വിനോദം",
    "Bills": "ബില്ലുകൾ",
    "Rent": "വാടക",
    "Other": "മറ്റുള്ളവ",
    "Expense added successfully!": "ചെലവ് വിജയകരമായി ചേർത്തു!",
    "All Expense Records": "എല്ലാ ചെലവ് രേഖകളും",
    "No expense records found.": "ചെലവ് രേഖകളൊന്നും കണ്ടെത്തിയില്ല.",
    "Search by category": "വിഭാഗം ഉപയോഗിച്ച് തിരയുക",
    "Type a category...": "ഒരു വിഭാഗം ടൈപ്പ് ചെയ്യുക...",
    "Filter by category": "വിഭാഗം അനുസരിച്ച് ഫിൽട്ടർ ചെയ്യുക",
    "All": "എല്ലാം",
    "Download Expense CSV": "ചെലവ് CSV ഡൗൺലോഡ് ചെയ്യുക",
    "Edit or Delete Expense": "ചെലവ് തിരുത്തുക അല്ലെങ്കിൽ നീക്കം ചെയ്യുക",
    "No expenses available.": "ചെലവുകളൊന്നും ലഭ്യമല്ല.",
    "Select expense record": "ചെലവ് രേഖ തിരഞ്ഞെടുക്കുക",
    "Update Expense": "ചെലവ് പുതുക്കുക",
    "Expense updated successfully!": "ചെലവ് വിജയകരമായി പുതുക്കി!",
    "Delete Selected Expense": "തിരഞ്ഞെടുത്ത ചെലവ് നീക്കം ചെയ്യുക",
    "Expense deleted successfully!": "ചെലവ് വിജയകരമായി നീക്കം ചെയ്തു!",

    "Budget Management": "ബജറ്റ് നിയന്ത്രണം",
    "Add / Update Budget": "ബജറ്റ് ചേർക്കുക / പുതുക്കുക",
    "View / Delete Budgets": "ബജറ്റുകൾ കാണുക / നീക്കം ചെയ്യുക",
    "Set a Monthly Budget": "പ്രതിമാസ ബജറ്റ് നിശ്ചയിക്കുക",
    "Budget Amount": "ബജറ്റ് തുക",
    "Choose a month": "ഒരു മാസം തിരഞ്ഞെടുക്കുക",
    "Save Budget": "ബജറ്റ് സംരക്ഷിക്കുക",
    "Enter a budget greater than zero.": "പൂജ്യത്തേക്കാൾ കൂടുതലുള്ള ബജറ്റ് തുക നൽകുക.",
    "Budget saved successfully!": "ബജറ്റ് വിജയകരമായി സംരക്ഷിച്ചു!",
    "Your Budgets": "നിങ്ങളുടെ ബജറ്റുകൾ",
    "No budgets created yet.": "ഇതുവരെ ബജറ്റുകൾ സൃഷ്ടിച്ചിട്ടില്ല.",
    "Budget": "ബജറ്റ്",
    "Delete": "നീക്കം ചെയ്യുക",
    "budget": "ബജറ്റ്",
    "Budget deleted.": "ബജറ്റ് നീക്കം ചെയ്തു.",

    "Analytics & Reports": "വിശകലനങ്ങളും റിപ്പോർട്ടുകളും",
    "Expense Analysis": "ചെലവ് വിശകലനം",
    "Monthly Report": "പ്രതിമാസ റിപ്പോർട്ട്",
    "Yearly Report": "വാർഷിക റിപ്പോർട്ട്",
    "Expense Category Analysis": "ചെലവ് വിഭാഗ വിശകലനം",
    "Add expenses to see your analysis.": "വിശകലനം കാണാൻ ചെലവുകൾ ചേർക്കുക.",
    "Expenses by Category": "വിഭാഗം അനുസരിച്ചുള്ള ചെലവുകൾ",
    "Total Spent by Category": "വിഭാഗം അനുസരിച്ചുള്ള ആകെ ചെലവ്",
    "Amount": "തുക",
    "Choose report month": "റിപ്പോർട്ട് മാസം തിരഞ്ഞെടുക്കുക",
    "Income": "വരുമാനം",
    "Expenses": "ചെലവുകൾ",
    "Balance": "ബാലൻസ്",
    "Download Monthly Report": "പ്രതിമാസ റിപ്പോർട്ട് ഡൗൺലോഡ് ചെയ്യുക",
    "Choose year": "വർഷം തിരഞ്ഞെടുക്കുക",
    "Yearly Income": "വാർഷിക വരുമാനം",
    "Yearly Expenses": "വാർഷിക ചെലവുകൾ",
    "Yearly Balance": "വാർഷിക ബാലൻസ്",
    "Monthly Income vs Expenses": "പ്രതിമാസ വരുമാനവും ചെലവുകളും",
    "Download Yearly Report": "വാർഷിക റിപ്പോർട്ട് ഡൗൺലോഡ് ചെയ്യുക",

    "Customise your ExpenseGuard preferences.": "നിങ്ങളുടെ ExpenseGuard ക്രമീകരണങ്ങൾ ഇഷ്ടാനുസരണം മാറ്റുക.",
    "General Settings": "പൊതുവായ ക്രമീകരണങ്ങൾ",
    "Choose Language": "ഭാഷ തിരഞ്ഞെടുക്കുക",
    "Currency": "നാണയം",
    "Date Format": "തീയതി ഫോർമാറ്റ്",
    "Colour Customisation": "നിറം ക്രമീകരിക്കുക",
    "Choose colours for your ExpenseGuard website.": "നിങ്ങളുടെ ExpenseGuard വെബ്സൈറ്റിനായി നിറങ്ങൾ തിരഞ്ഞെടുക്കുക.",
    "Background — Soft Rose": "പശ്ചാത്തലം — സോഫ്റ്റ് റോസ്",
    "Sidebar — Burgundy": "സൈഡ്ബാർ — ബർഗണ്ടി",
    "Cards — Blush": "കാർഡുകൾ — ബ്ലഷ്",
    "Text — Muted Rose": "ടെക്സ്റ്റ് — മ്യൂട്ടഡ് റോസ്",
    "Headings — Burgundy": "തലക്കെട്ടുകൾ — ബർഗണ്ടി",
    "Reset to Burgundy & Dusty Rose": "ബർഗണ്ടി & ഡസ്റ്റി റോസ് നിറങ്ങളിലേക്ക് പുനഃസജ്ജമാക്കുക",
    "About ExpenseGuard": "ExpenseGuard-നെക്കുറിച്ച്",
    "Features:": "സവിശേഷതകൾ:",
    "Track income": "വരുമാനം രേഖപ്പെടുത്തുക",
    "Record and manage expenses": "ചെലവുകൾ രേഖപ്പെടുത്തുകയും നിയന്ത്രിക്കുകയും ചെയ്യുക",
    "Create monthly budgets": "പ്രതിമാസ ബജറ്റുകൾ സൃഷ്ടിക്കുക",
    "Analyse spending patterns": "ചെലവുകളുടെ രീതി വിശകലനം ചെയ്യുക",
    "View monthly and yearly reports": "പ്രതിമാസ, വാർഷിക റിപ്പോർട്ടുകൾ കാണുക",
    "Download financial reports": "സാമ്പത്തിക റിപ്പോർട്ടുകൾ ഡൗൺലോഡ് ചെയ്യുക",
    "Customise website colours": "വെബ്സൈറ്റ് നിറങ്ങൾ ഇഷ്ടാനുസരണം മാറ്റുക",
    "Personal Finance Manager": "വ്യക്തിഗത സാമ്പത്തിക മാനേജർ",

    "English": "ഇംഗ്ലീഷ്",
    "Malayalam": "മലയാളം",
    "Indian Rupee (₹)": "ഇന്ത്യൻ രൂപ (₹)",
    "US Dollar ($)": "അമേരിക്കൻ ഡോളർ ($)",
    "Euro (€)": "യൂറോ (€)",
    "British Pound (£)": "ബ്രിട്ടീഷ് പൗണ്ട് (£)",
    "UAE Dirham (د.إ)": "യുഎഇ ദിർഹം (د.إ)"
}


def translate_ui(value):
    """Translate visible interface text into Malayalam."""

    if not isinstance(value, str):
        return value

    if st.session_state.get("language", "English") != "Malayalam":
        return value

    # Exact match first
    if value in MALAYALAM:
        return MALAYALAM[value]

    # Translate phrases inside longer messages
    translated = value

    for english, malayalam in sorted(
        MALAYALAM.items(),
        key=lambda item: len(item[0]),
        reverse=True
    ):
        translated = translated.replace(english, malayalam)

    return translated


def update_language():
    st.session_state.language = st.session_state.language_selector


# =====================================================
# 4. STREAMLIT TRANSLATION HELPERS
# =====================================================

# Save original Streamlit functions
_original_title = st.title
_original_header = st.header
_original_subheader = st.subheader
_original_write = st.write
_original_info = st.info
_original_success = st.success
_original_warning = st.warning
_original_error = st.error
_original_caption = st.caption
_original_button = st.button
_original_text_input = st.text_input
_original_text_area = st.text_area
_original_number_input = st.number_input
_original_selectbox = st._main.selectbox
_original_radio = st.radio
_original_tabs = st.tabs
_original_download_button = st.download_button
_original_dataframe = st.dataframe
_original_color_picker = st.color_picker
_original_sidebar_title = st.sidebar.title
_original_sidebar_caption = st.sidebar.caption
_original_sidebar_radio = st.sidebar.radio


def translated_title(*args, **kwargs):
    if args:
        args = (translate_ui(args[0]),) + args[1:]
    elif "body" in kwargs:
        kwargs["body"] = translate_ui(kwargs["body"])
    return _original_title(*args, **kwargs)


def translated_header(*args, **kwargs):
    if args:
        args = (translate_ui(args[0]),) + args[1:]
    elif "body" in kwargs:
        kwargs["body"] = translate_ui(kwargs["body"])
    return _original_header(*args, **kwargs)


def translated_subheader(*args, **kwargs):
    if args:
        args = (translate_ui(args[0]),) + args[1:]
    elif "body" in kwargs:
        kwargs["body"] = translate_ui(kwargs["body"])
    return _original_subheader(*args, **kwargs)


def translated_write(*args, **kwargs):
    translated_args = tuple(
        translate_ui(arg) if isinstance(arg, str) else arg
        for arg in args
    )
    return _original_write(*translated_args, **kwargs)


def translated_message(original_function):
    def wrapper(body, *args, **kwargs):
        return original_function(translate_ui(body), *args, **kwargs)
    return wrapper


def translated_caption(*args, **kwargs):
    if args:
        args = (translate_ui(args[0]),) + args[1:]
    elif "body" in kwargs:
        kwargs["body"] = translate_ui(kwargs["body"])
    return _original_caption(*args, **kwargs)


def translated_button(label, *args, **kwargs):
    return _original_button(
        translate_ui(label),
        *args,
        **kwargs
    )


def translated_text_input(label, *args, **kwargs):
    return _original_text_input(
        translate_ui(label),
        *args,
        **kwargs
    )


def translated_text_area(label, *args, **kwargs):
    if "placeholder" in kwargs and kwargs["placeholder"]:
        kwargs["placeholder"] = translate_ui(kwargs["placeholder"])

    return _original_text_area(
        translate_ui(label),
        *args,
        **kwargs
    )


def translated_number_input(label, *args, **kwargs):
    return _original_number_input(
        translate_ui(label),
        *args,
        **kwargs
    )



def translate_option(value):
    if isinstance(value, str):
        return translate_ui(value)
    return str(value)


def translated_selectbox(label, options, *args, **kwargs):
    translated_label = translate_ui(label)

    # Translate text options but safely display numbers.
    if "format_func" not in kwargs:
        kwargs["format_func"] = translate_option

    return _original_selectbox(
        translated_label,
        options,
        *args,
        **kwargs
    )



def translated_radio(label, options, *args, **kwargs):
    translated_label = translate_ui(label)

    if "format_func" not in kwargs:
        kwargs["format_func"] = translate_ui

    return _original_radio(
        translated_label,
        options,
        *args,
        **kwargs
    )


def translated_tabs(tabs, *args, **kwargs):
    translated_tabs_list = [
        translate_ui(tab) for tab in tabs
    ]

    return _original_tabs(
        translated_tabs_list,
        *args,
        **kwargs
    )


def translated_download_button(label, *args, **kwargs):
    return _original_download_button(
        translate_ui(label),
        *args,
        **kwargs
    )


def translated_dataframe(data=None, *args, **kwargs):
    if isinstance(data, pd.DataFrame):
        display_data = data.copy()

        display_data.columns = [
            translate_ui(str(column))
            for column in display_data.columns
        ]

        for column in display_data.columns:
            if display_data[column].dtype == object:
                display_data[column] = display_data[column].apply(
                    lambda value: translate_ui(value)
                    if isinstance(value, str)
                    else value
                )

        return _original_dataframe(
            display_data,
            *args,
            **kwargs
        )

    return _original_dataframe(data, *args, **kwargs)


def translated_color_picker(label, *args, **kwargs):
    return _original_color_picker(
        translate_ui(label),
        *args,
        **kwargs
    )


# Apply translated wrappers
st.title = translated_title
st.header = translated_header
st.subheader = translated_subheader
st.write = translated_write
st.info = translated_message(_original_info)
st.success = translated_message(_original_success)
st.warning = translated_message(_original_warning)
st.error = translated_message(_original_error)
st.caption = translated_caption
st.button = translated_button
st.text_input = translated_text_input
st.text_area = translated_text_area
st.number_input = translated_number_input
st.selectbox = translated_selectbox
st.radio = translated_radio
st.tabs = translated_tabs
st.download_button = translated_download_button
st.dataframe = translated_dataframe
st.color_picker = translated_color_picker

# Sidebar wrappers
st.sidebar.title = lambda *args, **kwargs: _original_sidebar_title(
    translate_ui(args[0]) if args else translate_ui(kwargs.get("body", "")),
    **kwargs
)

st.sidebar.caption = lambda *args, **kwargs: _original_sidebar_caption(
    translate_ui(args[0]) if args else translate_ui(kwargs.get("body", "")),
    **kwargs
)

st.sidebar.radio = lambda label, options, *args, **kwargs: _original_sidebar_radio(
    translate_ui(label),
    options,
    *args,
    format_func=kwargs.pop("format_func", translate_ui),
    **kwargs
)


# =====================================================
# 5. GLOBAL WEBSITE DESIGN
# =====================================================

colors = st.session_state.appearance_colours

st.markdown(
    f"""
    <style>

    /* Overall page */

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        background: {colors["background"]} !important;
    }}

    [data-testid="stHeader"] {{
        background: {colors["background"]} !important;
    }}

    /* Sidebar */

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {{
        background: {colors["sidebar"]} !important;
        border-right: 1px solid #D8BAC6;
    }}

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: #FFFFFF !important;
    }}

    /* Typography */

    .stApp p,
    .stApp label,
    .stApp li,
    .stApp small,
    .stApp td,
    .stApp th,
    .stApp [data-testid="stCaptionContainer"],
    .stApp [data-testid="stMarkdownContainer"] p {{
        color: {colors["text"]} !important;
    }}

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6 {{
        color: {colors["heading"]} !important;
        letter-spacing: -0.35px;
    }}

    /* Content spacing */

    .block-container {{
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }}

    /* Cards, metrics, forms and expanders */

    div[data-testid="stMetric"],
    div[data-testid="stExpander"],
    div[data-testid="stForm"] {{
        background: {colors["card"]} !important;
        border: 1px solid #EAD8DF !important;
        border-radius: 15px !important;
        padding: 14px !important;
        box-shadow: 0 3px 12px rgba(89, 43, 62, 0.055);
    }}

    div[data-testid="stMetricValue"] {{
        color: {colors["heading"]} !important;
        font-weight: 700 !important;
    }}

    div[data-testid="stMetricLabel"] {{
        color: #765A67 !important;
    }}

    /* Input fields and dropdowns */

    div[data-testid="stTextInput"] div[data-baseweb="input"],
    div[data-testid="stNumberInput"] div[data-baseweb="input"],
    div[data-testid="stDateInput"] div[data-baseweb="input"],
    div[data-testid="stTextArea"] div[data-baseweb="textarea"],
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background: {colors["card"]} !important;
        border: 1px solid #DCC2CC !important;
        border-radius: 9px !important;
    }}

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stDateInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] input {{
        color: {colors["text"]} !important;
        -webkit-text-fill-color: {colors["text"]} !important;
        caret-color: {colors["heading"]} !important;
    }}

    /* Buttons */

    div.stButton > button,
    div.stDownloadButton > button,
    div[data-testid="stFormSubmitButton"] button {{
        background: {colors["heading"]} !important;
        color: #FFFFFF !important;
        border: 1px solid {colors["heading"]} !important;
        border-radius: 10px !important;
        padding: 0.48rem 1rem !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out;
    }}

    div.stButton > button:hover,
    div.stDownloadButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover {{
        background: #722F4B !important;
        border-color: #722F4B !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 10px rgba(114, 47, 75, 0.18);
    }}

    /* Tabs */

    button[data-baseweb="tab"] {{
        color: #684B59 !important;
        font-weight: 600 !important;
    }}

    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #722F4B !important;
        border-bottom-color: #722F4B !important;
    }}

    /* Tables */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        background: {colors["card"]} !important;
        border: 1px solid #EAD8DF !important;
        border-radius: 12px !important;
        overflow: hidden;
    }}

    /* Dropdown popovers */

    div[data-baseweb="popover"] {{
        background: {colors["card"]} !important;
    }}

    /* Links and separators */

    .stApp a {{
        color: #722F4B !important;
    }}

    hr {{
        border-color: #DCC2CC !important;
    }}

    /* Progress bars */

    div[data-testid="stProgressBar"] > div > div {{
        background: #A85D79 !important;
    }}

    /* Alerts */

    div[data-testid="stAlert"] {{
        border-radius: 11px !important;
    }}

    /* Centered dashboard title */

    .dashboard-brand {{
        text-align: center;
        padding: 10px 0 20px 0;
    }}

    .dashboard-brand h1 {{
        color: {colors["heading"]} !important;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 4px;
    }}

    .dashboard-brand p {{
        color: {colors["text"]} !important;
        font-size: 1.05rem;
        margin-top: 0;
    }}

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 6. HELPER FUNCTIONS
# =====================================================

def money(value):
    return f"{st.session_state.currency}{float(value):,.2f}"


def format_date(value):
    try:
        d = datetime.strptime(str(value), "%Y-%m-%d").date()

        if st.session_state.date_format == "MM-DD-YYYY":
            return d.strftime("%m-%d-%Y")

        if st.session_state.date_format == "YYYY-MM-DD":
            return d.strftime("%Y-%m-%d")

        return d.strftime("%d-%m-%Y")

    except (ValueError, TypeError):
        return str(value)


def get_current_month():
    return date.today().strftime("%Y-%m")


def get_month_name(value):
    try:
        return datetime.strptime(value, "%Y-%m").strftime("%B %Y")
    except (ValueError, TypeError):
        return str(value)


def income_dataframe():
    return pd.DataFrame(
        get_income(),
        columns=["ID", "Amount", "Source", "Date"]
    )


def expense_dataframe():
    return pd.DataFrame(
        get_expenses(),
        columns=["ID", "Amount", "Category", "Date"]
    )


def budget_dataframe():
    return pd.DataFrame(
        get_budgets(),
        columns=["ID", "Category", "Amount", "Month"]
    )


def show_income_table(df):
    if df.empty:
        st.info("No income records found.")
        return

    display = df.copy()
    display["Amount"] = display["Amount"].apply(money)
    display["Date"] = display["Date"].apply(format_date)

    st.dataframe(display, use_container_width=True, hide_index=True)


def show_expense_table(df):
    if df.empty:
        st.info("No expense records found.")
        return

    display = df.copy()
    display["Amount"] = display["Amount"].apply(money)
    display["Date"] = display["Date"].apply(format_date)

    st.dataframe(display, use_container_width=True, hide_index=True)


# =====================================================
# 7. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown(
    """
    <div style="
        color: dustyrose;
        font-size: 25px;
        font-weight: bold;
        text-align: center;
        padding: 12px 0;
        visibility: visible;
        opacity: 1;
    ">
        💰 ExpenseGuard
    </div>
    """,
    unsafe_allow_html=True
)
st.sidebar.caption("Manage your money wisely")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Income",
        "Expenses",
        "Budgets",
        "Analytics & Reports",
        "Settings"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Your Personal Finance Manager")


# =====================================================
# 8. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.markdown(
        f"""
        <div class="dashboard-brand">
            <h1>💰 ExpenseGuard</h1>
            <p>{translate_ui("Personal Finance Manager")}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.title("📊 Dashboard")
    st.write("Welcome to your personal finance dashboard.")

    income_df = income_dataframe()
    expense_df = expense_dataframe()
    budget_df = budget_dataframe()

    month = get_current_month()

    if not income_df.empty:
        income_dates = pd.to_datetime(income_df["Date"])

        monthly_income = income_df[
            income_dates.dt.strftime("%Y-%m") == month
        ]["Amount"].sum()
    else:
        monthly_income = 0

    if not expense_df.empty:
        expense_dates = pd.to_datetime(expense_df["Date"])

        monthly_expense = expense_df[
            expense_dates.dt.strftime("%Y-%m") == month
        ]["Amount"].sum()
    else:
        monthly_expense = 0

    balance = monthly_income - monthly_expense

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Income", money(monthly_income))
    col2.metric("Monthly Expenses", money(monthly_expense))
    col3.metric("Monthly Balance", money(balance))

    st.divider()

    st.subheader("Recent Transactions")

    transactions = []

    if not income_df.empty:
        income_recent = income_df.copy()
        income_recent["Type"] = "Income"
        income_recent["Description"] = income_recent["Source"]

        transactions.append(
            income_recent[["Date", "Description", "Amount", "Type"]]
        )

    if not expense_df.empty:
        expense_recent = expense_df.copy()
        expense_recent["Type"] = "Expense"
        expense_recent["Description"] = expense_recent["Category"]

        transactions.append(
            expense_recent[["Date", "Description", "Amount", "Type"]]
        )

    if transactions:

        combined = pd.concat(transactions, ignore_index=True)
        combined["Date"] = pd.to_datetime(combined["Date"])

        combined = combined.sort_values(
            "Date", ascending=False
        ).head(10)

        combined["Date"] = combined["Date"].dt.strftime("%d-%m-%Y")
        combined["Amount"] = combined["Amount"].apply(money)

        st.dataframe(
            combined,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Your transactions will appear here.")

    st.divider()

    st.subheader("Current Month Budget Overview")

    current_budgets = budget_df[
        budget_df["Month"] == month
    ]

    if current_budgets.empty:
        st.info("No budgets created for this month.")

    else:
        for _, budget in current_budgets.iterrows():

            category = budget["Category"]
            limit = float(budget["Amount"])

            if not expense_df.empty:
                expense_dates = pd.to_datetime(expense_df["Date"])

                spent = expense_df[
                    (expense_df["Category"] == category) &
                    (expense_dates.dt.strftime("%Y-%m") == month)
                ]["Amount"].sum()
            else:
                spent = 0

            progress = spent / limit if limit > 0 else 0
            progress = min(progress, 1.0)

            st.write(f"**{translate_ui(category)}**")
            st.progress(progress)

            st.caption(
                f"{translate_ui('Spent:')} {money(spent)} / "
                f"{translate_ui('Budget:')} {money(limit)}"
            )

            if spent > limit:
                st.warning(
                    f"{translate_ui('You have exceeded your')} "
                    f"{translate_ui(category)} {translate_ui('budget.')}"
                )

            elif spent >= limit * 0.8:
                st.warning(
                    f"{translate_ui('You are close to your')} "
                    f"{translate_ui(category)} {translate_ui('budget limit.')}"
                )


# =====================================================
# 9. INCOME PAGE
# =====================================================

elif page == "Income":

    st.title("💵 Income Management")

    tab1, tab2, tab3 = st.tabs(
        ["Add Income", "View Income", "Edit / Delete Income"]
    )

    with tab1:

        st.subheader("Add New Income")

        with st.form("add_income_form"):

            amount = st.number_input(
                "Amount",
                min_value=0.0,
                step=100.0,
                format="%.2f"
            )

            source = st.text_input(
                "Income Source",
                placeholder="Example: Salary, Freelance"
            )

            income_date = st.date_input(
                "Date",
                value=date.today()
            )

            submitted = st.form_submit_button("Add Income")

            if submitted:

                if amount <= 0:
                    st.error("Enter an amount greater than zero.")

                elif not source.strip():
                    st.error("Please enter an income source.")

                else:
                    add_income(
                        amount,
                        source.strip(),
                        income_date.strftime("%Y-%m-%d")
                    )

                    st.success("Income added successfully!")
                    st.rerun()

    with tab2:

        st.subheader("All Income Records")

        df = income_dataframe()
        show_income_table(df)

        if not df.empty:
            csv = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Income CSV",
                csv,
                "income_records.csv",
                "text/csv"
            )

    with tab3:

        st.subheader("Edit or Delete Income")

        df = income_dataframe()

        if df.empty:
            st.info("No income records available.")

        else:

            options = {
                f"ID {row.ID} | {row.Source} | {money(row.Amount)} | {row.Date}":
                int(row.ID)
                for row in df.itertuples()
            }

            selected_label = st.selectbox(
                "Select income record",
                list(options.keys())
            )

            selected_id = options[selected_label]
            selected = df[df["ID"] == selected_id].iloc[0]

            with st.form("edit_income_form"):

                new_amount = st.number_input(
                    "Amount",
                    min_value=0.0,
                    value=float(selected["Amount"]),
                    step=100.0
                )

                new_source = st.text_input(
                    "Source",
                    value=str(selected["Source"])
                )

                try:
                    old_date = datetime.strptime(
                        str(selected["Date"]), "%Y-%m-%d"
                    ).date()
                except ValueError:
                    old_date = date.today()

                new_date = st.date_input("Date", value=old_date)

                update_clicked = st.form_submit_button("Update Income")

                if update_clicked:

                    if new_amount <= 0 or not new_source.strip():
                        st.error("Enter a valid amount and source.")

                    else:
                        update_income(
                            selected_id,
                            new_amount,
                            new_source.strip(),
                            new_date.strftime("%Y-%m-%d")
                        )

                        st.success("Income updated successfully!")
                        st.rerun()

            if st.button("Delete Selected Income", key="delete_income"):
                delete_income(selected_id)
                st.success("Income deleted successfully!")
                st.rerun()


# =====================================================
# 10. EXPENSES PAGE
# =====================================================

elif page == "Expenses":

    st.title("💳 Expense Management")

    tab1, tab2, tab3 = st.tabs(
        ["Add Expense", "View Expenses", "Edit / Delete Expenses"]
    )

    categories = [
        "Food", "Travel", "Shopping", "Education",
        "Health", "Entertainment", "Bills", "Rent", "Other"
    ]

    with tab1:

        st.subheader("Add New Expense")

        with st.form("add_expense_form"):

            amount = st.number_input(
                "Amount",
                min_value=0.0,
                step=100.0,
                format="%.2f"
            )

            category = st.selectbox(
                "Category",
                categories,
                format_func=translate_ui
            )

            expense_date = st.date_input(
                "Date",
                value=date.today()
            )

            submitted = st.form_submit_button("Add Expense")

            if submitted:

                if amount <= 0:
                    st.error("Enter an amount greater than zero.")

                else:
                    add_expense(
                        amount,
                        category,
                        expense_date.strftime("%Y-%m-%d")
                    )

                    st.success("Expense added successfully!")
                    st.rerun()

    with tab2:

        st.subheader("All Expense Records")

        df = expense_dataframe()

        if df.empty:
            st.info("No expense records found.")

        else:

            search = st.text_input(
                "Search by category",
                placeholder="Type a category..."
            )

            available_categories = ["All"] + sorted(
                df["Category"].unique().tolist()
            )

            selected_category = st.selectbox(
                "Filter by category",
                available_categories,
                format_func=translate_ui
            )

            filtered = df.copy()

            if search:
                filtered = filtered[
                    filtered["Category"].str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ]

            if selected_category != "All":
                filtered = filtered[
                    filtered["Category"] == selected_category
                ]

            show_expense_table(filtered)

            csv = filtered.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Expense CSV",
                csv,
                "expense_records.csv",
                "text/csv"
            )

    with tab3:

        st.subheader("Edit or Delete Expense")

        df = expense_dataframe()

        if df.empty:
            st.info("No expenses available.")

        else:

            options = {
                f"ID {row.ID} | {row.Category} | {money(row.Amount)} | {row.Date}":
                int(row.ID)
                for row in df.itertuples()
            }

            selected_label = st.selectbox(
                "Select expense record",
                list(options.keys())
            )

            selected_id = options[selected_label]
            selected = df[df["ID"] == selected_id].iloc[0]

            with st.form("edit_expense_form"):

                new_amount = st.number_input(
                    "Amount",
                    min_value=0.0,
                    value=float(selected["Amount"]),
                    step=100.0
                )

                category_index = (
                    categories.index(selected["Category"])
                    if selected["Category"] in categories else 0
                )

                new_category = st.selectbox(
                    "Category",
                    categories,
                    index=category_index,
                    format_func=translate_ui
                )

                try:
                    old_date = datetime.strptime(
                        str(selected["Date"]), "%Y-%m-%d"
                    ).date()
                except ValueError:
                    old_date = date.today()

                new_date = st.date_input("Date", value=old_date)

                update_clicked = st.form_submit_button("Update Expense")

                if update_clicked:

                    if new_amount <= 0:
                        st.error("Enter an amount greater than zero.")

                    else:
                        update_expense(
                            selected_id,
                            new_amount,
                            new_category,
                            new_date.strftime("%Y-%m-%d")
                        )

                        st.success("Expense updated successfully!")
                        st.rerun()

            if st.button("Delete Selected Expense", key="delete_expense"):
                delete_expense(selected_id)
                st.success("Expense deleted successfully!")
                st.rerun()


# =====================================================
# 11. BUDGET PAGE
# =====================================================

elif page == "Budgets":

    st.title("🎯 Budget Management")

    tab1, tab2 = st.tabs(
        ["Add / Update Budget", "View / Delete Budgets"]
    )

    budget_categories = [
        "Food", "Travel", "Shopping", "Education",
        "Health", "Entertainment", "Bills", "Rent", "Other"
    ]

    with tab1:

        st.subheader("Set a Monthly Budget")

        with st.form("budget_form"):

            category = st.selectbox(
                "Category",
                budget_categories,
                format_func=translate_ui
            )

            amount = st.number_input(
                "Budget Amount",
                min_value=0.0,
                step=100.0,
                format="%.2f"
            )

            selected_month = st.date_input(
                "Choose a month",
                value=date.today().replace(day=1)
            )

            submitted = st.form_submit_button("Save Budget")

            if submitted:

                if amount <= 0:
                    st.error("Enter a budget greater than zero.")

                else:
                    add_budget(
                        category,
                        amount,
                        selected_month.strftime("%Y-%m")
                    )

                    st.success("Budget saved successfully!")
                    st.rerun()

    with tab2:

        st.subheader("Your Budgets")

        df = budget_dataframe()

        if df.empty:
            st.info("No budgets created yet.")

        else:

            for _, row in df.iterrows():

                st.write(
                    f"**{translate_ui(row['Category'])} — "
                    f"{translate_ui(get_month_name(row['Month']))}**"
                )

                st.write(
                    f"{translate_ui('Budget')}: {money(row['Amount'])}"
                )

                if st.button(
                    f"{translate_ui('Delete')} "
                    f"{translate_ui(row['Category'])} "
                    f"{translate_ui('budget')} ({row['Month']})",
                    key=f"delete_budget_{row['ID']}"
                ):

                    delete_budget(int(row["ID"]))
                    st.success("Budget deleted.")
                    st.rerun()

                st.divider()


# =====================================================
# 12. ANALYTICS & REPORTS
# =====================================================

elif page == "Analytics & Reports":

    st.title("📈 Analytics & Reports")

    income_df = income_dataframe()
    expense_df = expense_dataframe()

    tab1, tab2, tab3 = st.tabs(
        ["Expense Analysis", "Monthly Report", "Yearly Report"]
    )

    # EXPENSE ANALYSIS

    with tab1:

        st.subheader("Expense Category Analysis")

        if expense_df.empty:
            st.info("Add expenses to see your analysis.")

        else:

            category_totals = expense_df.groupby(
                "Category"
            )["Amount"].sum()

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Expenses by Category**")

                fig, ax = plt.subplots()

                category_totals.plot(
                    kind="pie",
                    autopct="%1.1f%%",
                    labels=[
                        translate_ui(category)
                        for category in category_totals.index
                    ],
                    ax=ax
                )

                ax.set_ylabel("")
                st.pyplot(fig)
                plt.close(fig)

            with col2:

                st.write("**Total Spent by Category**")

                fig, ax = plt.subplots()

                translated_totals = category_totals.copy()
                translated_totals.index = [
                    translate_ui(category)
                    for category in translated_totals.index
                ]

                translated_totals.plot(
                    kind="bar",
                    ax=ax
                )

                ax.set_ylabel(translate_ui("Amount"))
                ax.set_xlabel(translate_ui("Category"))

                plt.xticks(rotation=45)

                st.pyplot(fig)
                plt.close(fig)

    # MONTHLY REPORT

    with tab2:

        st.subheader("Monthly Income and Expense Report")

        month_value = st.date_input(
            "Choose report month",
            value=date.today().replace(day=1),
            key="monthly_report_date"
        ).strftime("%Y-%m")

        if not income_df.empty:

            income_dates = pd.to_datetime(income_df["Date"])

            monthly_income = income_df[
                income_dates.dt.strftime("%Y-%m") == month_value
            ]["Amount"].sum()

        else:
            monthly_income = 0

        if not expense_df.empty:

            expense_dates = pd.to_datetime(expense_df["Date"])

            monthly_expense = expense_df[
                expense_dates.dt.strftime("%Y-%m") == month_value
            ]["Amount"].sum()

        else:
            monthly_expense = 0

        monthly_balance = monthly_income - monthly_expense

        col1, col2, col3 = st.columns(3)

        col1.metric(translate_ui("Income"), money(monthly_income))
        col2.metric(translate_ui("Expenses"), money(monthly_expense))
        col3.metric(translate_ui("Balance"), money(monthly_balance))

        report = pd.DataFrame({
            "Description": ["Income", "Expenses", "Balance"],
            "Amount": [
                monthly_income,
                monthly_expense,
                monthly_balance
            ]
        })

        st.dataframe(report, use_container_width=True, hide_index=True)

        st.download_button(
            "Download Monthly Report",
            report.to_csv(index=False).encode("utf-8"),
            f"monthly_report_{month_value}.csv",
            "text/csv"
        )

    # YEARLY REPORT

    with tab3:

        st.subheader("Yearly Report")

        selected_year = st.selectbox(
            "Choose year",
            list(range(date.today().year, 2019, -1))
        )

        if not income_df.empty:

            yearly_income_df = income_df.copy()
            yearly_income_df["Date"] = pd.to_datetime(
                yearly_income_df["Date"]
            )

            yearly_income = yearly_income_df[
                yearly_income_df["Date"].dt.year == selected_year
            ]["Amount"].sum()

        else:
            yearly_income = 0

        if not expense_df.empty:

            yearly_expense_df = expense_df.copy()
            yearly_expense_df["Date"] = pd.to_datetime(
                yearly_expense_df["Date"]
            )

            yearly_expense = yearly_expense_df[
                yearly_expense_df["Date"].dt.year == selected_year
            ]["Amount"].sum()

        else:
            yearly_expense = 0

        yearly_balance = yearly_income - yearly_expense

        col1, col2, col3 = st.columns(3)

        col1.metric("Yearly Income", money(yearly_income))
        col2.metric("Yearly Expenses", money(yearly_expense))
        col3.metric("Yearly Balance", money(yearly_balance))

        monthly_data = []

        for month_number in range(1, 13):

            month_key = f"{selected_year}-{month_number:02d}"

            if not income_df.empty:

                income_dates = pd.to_datetime(income_df["Date"])

                month_income = income_df[
                    income_dates.dt.strftime("%Y-%m") == month_key
                ]["Amount"].sum()

            else:
                month_income = 0

            if not expense_df.empty:

                expense_dates = pd.to_datetime(expense_df["Date"])

                month_expense = expense_df[
                    expense_dates.dt.strftime("%Y-%m") == month_key
                ]["Amount"].sum()

            else:
                month_expense = 0

            monthly_data.append({
                "Month": calendar.month_abbr[month_number],
                "Income": month_income,
                "Expenses": month_expense
            })

        monthly_df = pd.DataFrame(monthly_data)

        st.write("**Monthly Income vs Expenses**")

        fig, ax = plt.subplots()

        monthly_df.plot(
            x="Month",
            y=["Income", "Expenses"],
            kind="line",
            marker="o",
            ax=ax
        )

        ax.set_ylabel("Amount")
        st.pyplot(fig)
        plt.close(fig)

        st.dataframe(
            monthly_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Yearly Report",
            monthly_df.to_csv(index=False).encode("utf-8"),
            f"yearly_report_{selected_year}.csv",
            "text/csv"
        )


# =====================================================
# 13. SETTINGS PAGE
# =====================================================

elif page == "Settings":

    st.title("⚙️ Settings")

    st.write("Customise your ExpenseGuard preferences.")

    # GENERAL SETTINGS

    st.subheader("General Settings")

    st.selectbox(
        "Choose Language",
        ["English", "Malayalam"],
        index=["English", "Malayalam"].index(
            st.session_state.language
        ),
        format_func=lambda value: (
            "English" if value == "English" else "മലയാളം"
        ),
        key="language_selector",
        on_change=update_language
    )

    currency_options = {
        "Indian Rupee (₹)": "₹",
        "US Dollar ($)": "$",
        "Euro (€)": "€",
        "British Pound (£)": "£",
        "UAE Dirham (د.إ)": "د.إ"
    }

    currency_labels = list(currency_options.keys())

    current_currency_label = next(
        (
            label for label, symbol in currency_options.items()
            if symbol == st.session_state.currency
        ),
        currency_labels[0]
    )

    selected_currency = st.selectbox(
        "Currency",
        currency_labels,
        index=currency_labels.index(current_currency_label),
        format_func=translate_ui
    )

    st.session_state.currency = currency_options[selected_currency]

    date_options = [
        "DD-MM-YYYY",
        "MM-DD-YYYY",
        "YYYY-MM-DD"
    ]

    st.session_state.date_format = st.selectbox(
        "Date Format",
        date_options,
        index=date_options.index(st.session_state.date_format)
    )

    st.divider()

    # COLOUR CUSTOMISATION

    st.subheader("🎨 Colour Customisation")

    st.write("Choose colours for your ExpenseGuard website.")

    colour_settings = [
        ("Background — Soft Rose", "background"),
        ("Sidebar — Burgundy", "sidebar"),
        ("Cards — Blush", "card"),
        ("Text — Muted Rose", "text"),
        ("Headings — Burgundy", "heading")
    ]

    for colour_label, colour_key in colour_settings:

        st.color_picker(
            colour_label,
            key=f"picker_{colour_key}"
        )

    st.session_state.appearance_colours = {
        colour_key: st.session_state[f"picker_{colour_key}"]
        for colour_key in DEFAULT_COLOURS
    }

    # RESET BUTTON

    st.button(
        "Reset to Burgundy & Dusty Rose",
        on_click=reset_colour_theme,
        use_container_width=False
    )

    st.divider()

    # ABOUT

    st.subheader("About ExpenseGuard")

    st.write(
        """
        ExpenseGuard is a personal finance management application.

        **Features:**
        - Track income
        - Record and manage expenses
        - Create monthly budgets
        - Analyse spending patterns
        - View monthly and yearly reports
        - Download financial reports
        - Customise website colours
        """
    )

    st.caption("ExpenseGuard | Personal Finance Manager")