
import streamlit as st
import sqlite3
import hashlib
import secrets
import hmac
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date, datetime


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ExpenseGuard",
    page_icon="💰",
    layout="wide"
)

DB_NAME = "expenseguard_multiuser.db"


# =====================================================
# 2. DATABASE SETUP
# =====================================================

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            source TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            month TEXT NOT NULL,
            UNIQUE(user_id, category, month),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


create_tables()


# =====================================================
# 3. PASSWORD SECURITY
# =====================================================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


def register_user(username, password):
    username = username.strip().lower()

    if not username or not password:
        return False, "Please fill in all fields."

    if len(username) < 3:
        return False, "Username must have at least 3 characters."

    if len(password) < 8:
        return False, "Password must have at least 8 characters."

    salt = secrets.token_bytes(16).hex()
    password_hash = hash_password(password, salt)

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (username, salt, password_hash)
            VALUES (?, ?, ?)
        """, (username, salt, password_hash))

        conn.commit()
        conn.close()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "This username is already taken."


def login_user(username, password):
    username = username.strip().lower()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, salt, password_hash
        FROM users
        WHERE username = ?
    """, (username,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return None

    user_id, saved_username, salt, saved_hash = user

    entered_hash = hash_password(password, salt)

    if hmac.compare_digest(entered_hash, saved_hash):
        return {
            "id": user_id,
            "username": saved_username
        }

    return None


# =====================================================
# 4. DATABASE FUNCTIONS
# =====================================================

def add_income(user_id, amount, source, entry_date):
    conn = get_connection()

    conn.execute("""
        INSERT INTO income (user_id, amount, source, date)
        VALUES (?, ?, ?, ?)
    """, (user_id, amount, source, entry_date))

    conn.commit()
    conn.close()


def get_income(user_id):
    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT id AS ID, amount AS Amount,
               source AS Source, date AS Date
        FROM income
        WHERE user_id = ?
        ORDER BY date DESC
    """, conn, params=(user_id,))

    conn.close()
    return df


def delete_income(user_id, record_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM income
        WHERE id = ? AND user_id = ?
    """, (record_id, user_id))

    conn.commit()
    conn.close()


def add_expense(user_id, amount, category, entry_date):
    conn = get_connection()

    conn.execute("""
        INSERT INTO expenses (user_id, amount, category, date)
        VALUES (?, ?, ?, ?)
    """, (user_id, amount, category, entry_date))

    conn.commit()
    conn.close()


def get_expenses(user_id):
    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT id AS ID, amount AS Amount,
               category AS Category, date AS Date
        FROM expenses
        WHERE user_id = ?
        ORDER BY date DESC
    """, conn, params=(user_id,))

    conn.close()
    return df


def delete_expense(user_id, record_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM expenses
        WHERE id = ? AND user_id = ?
    """, (record_id, user_id))

    conn.commit()
    conn.close()


def add_budget(user_id, category, amount, month):
    conn = get_connection()

    conn.execute("""
        INSERT INTO budgets (user_id, category, amount, month)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, category, month)
        DO UPDATE SET amount = excluded.amount
    """, (user_id, category, amount, month))

    conn.commit()
    conn.close()


def get_budgets(user_id):
    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT id AS ID, category AS Category,
               amount AS Amount, month AS Month
        FROM budgets
        WHERE user_id = ?
        ORDER BY month DESC
    """, conn, params=(user_id,))

    conn.close()
    return df


def delete_budget(user_id, record_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM budgets
        WHERE id = ? AND user_id = ?
    """, (record_id, user_id))

    conn.commit()
    conn.close()


# =====================================================
# 5. DESIGN AND DEFAULT SETTINGS
# =====================================================

DEFAULT_COLOURS = {
    "background": "#E8C5CC",
    "sidebar": "#722F4B",
    "card": "#F7DDE2",
    "text": "#A66F80",
    "heading": "#722F4B"
}

for key, value in DEFAULT_COLOURS.items():
    st.session_state.setdefault(f"colour_{key}", value)

st.session_state.setdefault("language", "English")
st.session_state.setdefault("currency", "₹")
st.session_state.setdefault("date_format", "DD-MM-YYYY")


def reset_colours():
    for key, value in DEFAULT_COLOURS.items():
        st.session_state[f"colour_{key}"] = value


colours = {
    key: st.session_state[f"colour_{key}"]
    for key in DEFAULT_COLOURS
}

st.markdown(f"""
<style>
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="stHeader"] {{
    background: {colours['background']} !important;
}}

[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
    background: {colours['sidebar']} !important;
}}

[data-testid="stSidebar"] * {{
    color: white !important;
}}

.stApp p, .stApp label, .stApp li, .stApp td, .stApp th,
.stApp [data-testid="stCaptionContainer"] {{
    color: {colours['text']} !important;
}}

.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{
    color: {colours['heading']} !important;
}}

div[data-testid="stMetric"], div[data-testid="stExpander"],
div[data-testid="stForm"] {{
    background: {colours['card']} !important;
    border: 1px solid #EAD8DF !important;
    border-radius: 15px !important;
    padding: 14px !important;
}}

div.stButton > button, div.stDownloadButton > button,
div[data-testid="stFormSubmitButton"] button {{
    background: #722F4B !important;
    color: white !important;
    border: 1px solid #722F4B !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}}

div.stButton > button:hover, div.stDownloadButton > button:hover,
div[data-testid="stFormSubmitButton"] button:hover {{
    background: #542138 !important;
    color: white !important;
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
}}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 6. SESSION STATE
# =====================================================

if "user" not in st.session_state:
    st.session_state.user = None


# =====================================================
# 7. LOGIN AND REGISTRATION
# =====================================================

def authentication_page():

    st.markdown(
        "<h1 style='text-align:center;'>💰 ExpenseGuard</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Your Personal Finance Manager"
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    tab1, tab2 = st.tabs(["Login", "Create Account"])

    with tab1:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                user = login_user(username, password)

                if user:
                    st.session_state.user = user
                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error("Incorrect username or password.")

    with tab2:

        st.subheader("Create Your Account")

        with st.form("register_form"):

            new_username = st.text_input(
                "Choose a username"
            )

            new_password = st.text_input(
                "Create a password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Register",
                use_container_width=True
            )

            if submitted:

                if new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    success, message = register_user(
                        new_username,
                        new_password
                    )

                    if success:
                        st.success(message)
                        st.info("You can now log in.")

                    else:
                        st.error(message)


# =====================================================
# 8. HELPER FUNCTIONS AND LANGUAGE SUPPORT
# =====================================================

MALAYALAM = {
    "Dashboard": "ഡാഷ്ബോർഡ്",
    "Income": "വരുമാനം",
    "Expenses": "ചെലവുകൾ",
    "Budgets": "ബജറ്റുകൾ",
    "Analytics & Reports": "വിശകലനവും റിപ്പോർട്ടുകളും",
    "Settings": "ക്രമീകരണങ്ങൾ",
    "Navigation": "നാവിഗേഷൻ",
    "Manage your money wisely": "നിങ്ങളുടെ പണം വിവേകത്തോടെ കൈകാര്യം ചെയ്യുക",
    "Monthly Income": "പ്രതിമാസ വരുമാനം",
    "Monthly Expenses": "പ്രതിമാസ ചെലവുകൾ",
    "Monthly Balance": "പ്രതിമാസ ബാലൻസ്",
    "Recent Transactions": "സമീപകാല ഇടപാടുകൾ",
    "Current Month Budget Overview": "ഈ മാസത്തെ ബജറ്റ് അവലോകനം",
    "Income Management": "വരുമാന നിയന്ത്രണം",
    "Add Income": "വരുമാനം ചേർക്കുക",
    "View Income": "വരുമാനം കാണുക",
    "Delete Income": "വരുമാനം ഇല്ലാതാക്കുക",
    "Income Source": "വരുമാനത്തിന്റെ ഉറവിടം",
    "Amount": "തുക",
    "Date": "തീയതി",
    "Expense Management": "ചെലവ് നിയന്ത്രണം",
    "Add Expense": "ചെലവ് ചേർക്കുക",
    "View Expenses": "ചെലവുകൾ കാണുക",
    "Delete Expense": "ചെലവ് ഇല്ലാതാക്കുക",
    "Category": "വിഭാഗം",
    "Budget Management": "ബജറ്റ് നിയന്ത്രണം",
    "Add / Update Budget": "ബജറ്റ് ചേർക്കുക / പുതുക്കുക",
    "View / Delete Budgets": "ബജറ്റുകൾ കാണുക / ഇല്ലാതാക്കുക",
    "Budget Amount": "ബജറ്റ് തുക",
    "Save Budget": "ബജറ്റ് സംരക്ഷിക്കുക",
    "Expense Analysis": "ചെലവ് വിശകലനം",
    "Monthly Report": "പ്രതിമാസ റിപ്പോർട്ട്",
    "Yearly Report": "വാർഷിക റിപ്പോർട്ട്",
    "Choose report month": "റിപ്പോർട്ടിനായി മാസം തിരഞ്ഞെടുക്കുക",
    "Choose year": "വർഷം തിരഞ്ഞെടുക്കുക",
    "General Settings": "പൊതുവായ ക്രമീകരണങ്ങൾ",
    "Choose Language": "ഭാഷ തിരഞ്ഞെടുക്കുക",
    "Currency": "നാണയം",
    "Date Format": "തീയതി ഫോർമാറ്റ്",
    "Colour Customisation": "നിറം ഇഷ്ടാനുസൃതമാക്കൽ",
    "Website Background": "വെബ്സൈറ്റ് പശ്ചാത്തലം",
    "Sidebar Background": "സൈഡ്ബാർ പശ്ചാത്തലം",
    "Cards and Boxes Background": "കാർഡുകളുടെയും ബോക്സുകളുടെയും പശ്ചാത്തലം",
    "Text Colour": "ടെക്സ്റ്റ് നിറം",
    "Heading Colour": "തലക്കെട്ടിന്റെ നിറം",
    "Restore Default Colours": "സ്ഥിര നിറങ്ങൾ പുനഃസ്ഥാപിക്കുക",
    "Logout": "ലോഗ് ഔട്ട്",
    "Login": "ലോഗിൻ",
    "Create Account": "അക്കൗണ്ട് സൃഷ്ടിക്കുക",
    "Username": "ഉപയോക്തൃനാമം",
    "Password": "പാസ്‌വേഡ്",
    "Download Income CSV": "വരുമാന CSV ഡൗൺലോഡ് ചെയ്യുക",
    "Download Expense CSV": "ചെലവ് CSV ഡൗൺലോഡ് ചെയ്യുക",
    "Download Monthly Report": "പ്രതിമാസ റിപ്പോർട്ട് ഡൗൺലോഡ് ചെയ്യുക",
    "Download Yearly Report": "വാർഷിക റിപ്പോർട്ട് ഡൗൺലോഡ് ചെയ്യുക",
    "Welcome Back": "വീണ്ടും സ്വാഗതം",
    "Welcome to your personal finance dashboard.": "നിങ്ങളുടെ വ്യക്തിഗത ധനകാര്യ ഡാഷ്ബോർഡിലേക്ക് സ്വാഗതം.",
    "Your Income Records": "നിങ്ങളുടെ വരുമാന രേഖകൾ",
    "Your Expense Records": "നിങ്ങളുടെ ചെലവ് രേഖകൾ",
    "Your Budgets": "നിങ്ങളുടെ ബജറ്റുകൾ",
    "All": "എല്ലാം",
    "Food": "ഭക്ഷണം",
    "Travel": "യാത്ര",
    "Shopping": "ഷോപ്പിംഗ്",
    "Education": "വിദ്യാഭ്യാസം",
    "Health": "ആരോഗ്യം",
    "Entertainment": "വിനോദം",
    "Bills": "ബില്ലുകൾ",
    "Rent": "വാടക",
    "Other": "മറ്റുള്ളവ",
    "Balance": "ബാലൻസ്",
    "Type": "തരം",
    "Description": "വിവരണം",
    "Month": "മാസം",
    "Indian Rupee (₹)": "ഇന്ത്യൻ രൂപ (₹)",
    "US Dollar ($)": "അമേരിക്കൻ ഡോളർ ($)",
    "Euro (€)": "യൂറോ (€)",
    "British Pound (£)": "ബ്രിട്ടീഷ് പൗണ്ട് (£)",
    "UAE Dirham (د.إ)": "യു.എ.ഇ. ദിർഹം (د.إ)"
}


HINDI = {
    "Dashboard": "डैशबोर्ड",
    "Income": "आय",
    "Expenses": "खर्च",
    "Budgets": "बजट",
    "Analytics & Reports": "विश्लेषण और रिपोर्ट",
    "Settings": "सेटिंग्स",
    "Navigation": "नेविगेशन",
    "Manage your money wisely": "अपने पैसे को समझदारी से प्रबंधित करें",
    "Monthly Income": "मासिक आय",
    "Monthly Expenses": "मासिक खर्च",
    "Monthly Balance": "मासिक शेष",
    "Recent Transactions": "हाल के लेन-देन",
    "Current Month Budget Overview": "इस महीने के बजट का विवरण",
    "Income Management": "आय प्रबंधन",
    "Add Income": "आय जोड़ें",
    "View Income": "आय देखें",
    "Delete Income": "आय हटाएँ",
    "Income Source": "आय का स्रोत",
    "Amount": "राशि",
    "Date": "तारीख",
    "Expense Management": "खर्च प्रबंधन",
    "Add Expense": "खर्च जोड़ें",
    "View Expenses": "खर्च देखें",
    "Delete Expense": "खर्च हटाएँ",
    "Category": "श्रेणी",
    "Budget Management": "बजट प्रबंधन",
    "Add / Update Budget": "बजट जोड़ें / अपडेट करें",
    "View / Delete Budgets": "बजट देखें / हटाएँ",
    "Budget Amount": "बजट राशि",
    "Save Budget": "बजट सहेजें",
    "Expense Analysis": "खर्च विश्लेषण",
    "Monthly Report": "मासिक रिपोर्ट",
    "Yearly Report": "वार्षिक रिपोर्ट",
    "Choose report month": "रिपोर्ट का महीना चुनें",
    "Choose year": "वर्ष चुनें",
    "General Settings": "सामान्य सेटिंग्स",
    "Choose Language": "भाषा चुनें",
    "Currency": "मुद्रा",
    "Date Format": "तारीख का प्रारूप",
    "Colour Customisation": "रंग अनुकूलन",
    "Website Background": "वेबसाइट पृष्ठभूमि",
    "Sidebar Background": "साइडबार पृष्ठभूमि",
    "Cards and Boxes Background": "कार्ड और बॉक्स पृष्ठभूमि",
    "Text Colour": "टेक्स्ट का रंग",
    "Heading Colour": "शीर्षक का रंग",
    "Restore Default Colours": "डिफ़ॉल्ट रंग बहाल करें",
    "Logout": "लॉग आउट",
    "Login": "लॉगिन",
    "Create Account": "खाता बनाएँ",
    "Username": "उपयोगकर्ता नाम",
    "Password": "पासवर्ड",
    "Download Income CSV": "आय CSV डाउनलोड करें",
    "Download Expense CSV": "खर्च CSV डाउनलोड करें",
    "Download Monthly Report": "मासिक रिपोर्ट डाउनलोड करें",
    "Download Yearly Report": "वार्षिक रिपोर्ट डाउनलोड करें",
    "Welcome Back": "वापसी पर स्वागत है",
    "Your Income Records": "आपकी आय के रिकॉर्ड",
    "Your Expense Records": "आपके खर्च के रिकॉर्ड",
    "Your Budgets": "आपके बजट",
    "All": "सभी",
    "Food": "भोजन",
    "Travel": "यात्रा",
    "Shopping": "खरीदारी",
    "Education": "शिक्षा",
    "Health": "स्वास्थ्य",
    "Entertainment": "मनोरंजन",
    "Bills": "बिल",
    "Rent": "किराया",
    "Other": "अन्य",
    "Balance": "शेष",
    "Type": "प्रकार",
    "Description": "विवरण",
    "Month": "महीना",
    "Indian Rupee (₹)": "भारतीय रुपया (₹)",
    "US Dollar ($)": "अमेरिकी डॉलर ($)",
    "Euro (€)": "यूरो (€)",
    "British Pound (£)": "ब्रिटिश पाउंड (£)",
    "UAE Dirham (د.إ)": "यूएई दिरहम (د.إ)"
}


def translate_ui(value):
    language = st.session_state.get("language", "English")

    dictionary = (
        MALAYALAM if language == "Malayalam"
        else HINDI if language == "Hindi"
        else {}
    )

    if not isinstance(value, str):
        return value

    for english in sorted(dictionary, key=len, reverse=True):
        value = value.replace(english, dictionary[english])

    return value


def money(value):
    return f"{st.session_state.get('currency', '₹')}{float(value):,.2f}"


def format_date(value):
    try:
        parsed = datetime.strptime(str(value)[:10], "%Y-%m-%d")

        fmt = st.session_state.get(
            "date_format",
            "DD-MM-YYYY"
        )

        pattern = {
            "DD-MM-YYYY": "%d-%m-%Y",
            "MM-DD-YYYY": "%m-%d-%Y",
            "YYYY-MM-DD": "%Y-%m-%d"
        }[fmt]

        return parsed.strftime(pattern)

    except (ValueError, TypeError):
        return str(value)


def current_month():
    return date.today().strftime("%Y-%m")


def show_table(df):

    if df.empty:
        st.info("No records found yet.")

    else:
        display = df.copy()

        if "Amount" in display.columns:
            display["Amount"] = display["Amount"].apply(money)

        if "Date" in display.columns:
            display["Date"] = display["Date"].apply(format_date)

        if "Month" in display.columns:
            display["Month"] = display["Month"].apply(
                lambda x: datetime.strptime(
                    str(x), "%Y-%m"
                ).strftime("%B %Y") if len(str(x)) == 7 else x
            )

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# TRANSLATION WRAPPERS
# =====================================================

def _wrap_streamlit_text(name):

    original = getattr(st, name)

    def wrapped(*args, **kwargs):

        args = list(args)

        if args and isinstance(args[0], str):
            args[0] = translate_ui(args[0])

        if isinstance(kwargs.get("label"), str):
            kwargs["label"] = translate_ui(kwargs["label"])

        if isinstance(kwargs.get("placeholder"), str):
            kwargs["placeholder"] = translate_ui(
                kwargs["placeholder"]
            )

        return original(*args, **kwargs)

    setattr(st, name, wrapped)


for _name in (
    "title",
    "header",
    "subheader",
    "write",
    "caption",
    "info",
    "warning",
    "success",
    "error",
    "text_input",
    "number_input",
    "date_input",
    "button",
    "download_button",
    "form_submit_button",
    "metric"
):
    _wrap_streamlit_text(_name)


_original_tabs = st.tabs


def _translated_tabs(labels):
    return _original_tabs([
        translate_ui(label) for label in labels
    ])


st.tabs = _translated_tabs


_original_radio = st.radio


def _translated_radio(label, options, *args, **kwargs):
    kwargs.setdefault("format_func", translate_ui)

    return _original_radio(
        translate_ui(label),
        options,
        *args,
        **kwargs
    )


st.radio = _translated_radio


# IMPORTANT:
# Do not wrap st.selectbox here.
# Keeping the original selectbox prevents the recursive
# TypeError that occurred in the earlier version.


_sidebar_text_functions = (
    "title",
    "header",
    "subheader",
    "caption",
    "write"
)


for _name in _sidebar_text_functions:

    _original_sidebar_function = getattr(
        st.sidebar,
        _name
    )

    def _make_sidebar_wrapper(original):

        def wrapped(*args, **kwargs):

            args = list(args)

            if args and isinstance(args[0], str):
                args[0] = translate_ui(args[0])

            return original(*args, **kwargs)

        return wrapped

    setattr(
        st.sidebar,
        _name,
        _make_sidebar_wrapper(_original_sidebar_function)
    )


_original_sidebar_radio = st.sidebar.radio


def _translated_sidebar_radio(label, options, *args, **kwargs):

    kwargs.setdefault("format_func", translate_ui)

    return _original_sidebar_radio(
        translate_ui(label),
        options,
        *args,
        **kwargs
    )


st.sidebar.radio = _translated_sidebar_radio


# =====================================================
# 9. MAIN APPLICATION
# =====================================================

if st.session_state.user is None:

    authentication_page()

else:

    user_id = st.session_state.user["id"]
    username = st.session_state.user["username"]

    income_df = get_income(user_id)
    expense_df = get_expenses(user_id)
    budget_df = get_budgets(user_id)

    st.sidebar.title("💰 ExpenseGuard")
    st.sidebar.caption("Manage your money wisely")
    st.sidebar.divider()

    st.sidebar.write(f"Welcome, **{username}**!")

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

    if st.sidebar.button(
        "Logout",
        use_container_width=True
    ):
        st.session_state.user = None
        st.rerun()


    # =================================================
    # 10. DASHBOARD
    # =================================================

    if page == "Dashboard":

        st.markdown(
            """
            <h1 style='text-align:center;
                       color:#722F4B;
                       margin-bottom:8px;'>
                💰 ExpenseGuard
            </h1>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <p style='text-align:center;
                      color:#A66F80;
                      margin-top:0;'>
                Personal Finance Management
            </p>
            """,
            unsafe_allow_html=True
        )

        st.title("📊 Dashboard")
        st.write(f"Welcome back, {username}!")

        month = current_month()

        monthly_income = income_df[
            income_df["Date"].str[:7] == month
        ]["Amount"].sum()

        monthly_expense = expense_df[
            expense_df["Date"].str[:7] == month
        ]["Amount"].sum()

        balance = monthly_income - monthly_expense

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Monthly Income",
            money(monthly_income)
        )

        col2.metric(
            "Monthly Expenses",
            money(monthly_expense)
        )

        col3.metric(
            "Monthly Balance",
            money(balance)
        )

        st.divider()

        st.subheader("Recent Transactions")

        transactions = []

        if not income_df.empty:

            temp = income_df.copy()
            temp["Type"] = "Income"
            temp["Description"] = temp["Source"]

            transactions.append(
                temp[[
                    "Date",
                    "Description",
                    "Amount",
                    "Type"
                ]]
            )

        if not expense_df.empty:

            temp = expense_df.copy()
            temp["Type"] = "Expense"
            temp["Description"] = temp["Category"]

            transactions.append(
                temp[[
                    "Date",
                    "Description",
                    "Amount",
                    "Type"
                ]]
            )

        if transactions:

            combined = pd.concat(
                transactions,
                ignore_index=True
            )

            combined = combined.sort_values(
                "Date",
                ascending=False
            ).head(10)

            combined["Amount"] = combined["Amount"].apply(money)
            combined["Date"] = combined["Date"].apply(format_date)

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

            for _, row in current_budgets.iterrows():

                category = row["Category"]
                limit = float(row["Amount"])

                spent = expense_df[
                    (expense_df["Category"] == category) &
                    (expense_df["Date"].str[:7] == month)
                ]["Amount"].sum()

                progress = (
                    min(spent / limit, 1.0)
                    if limit > 0 else 0
                )

                st.write(f"**{category}**")
                st.progress(progress)

                st.caption(
                    f"Spent: {money(spent)} / "
                    f"Budget: {money(limit)}"
                )

                if spent > limit:
                    st.warning("You have exceeded this budget.")

                elif spent >= limit * 0.8:
                    st.warning("You are close to your budget limit.")


    # =================================================
    # 11. INCOME
    # =================================================

    elif page == "Income":

        st.title("💵 Income Management")

        tab1, tab2, tab3 = st.tabs(
            [
                "Add Income",
                "View Income",
                "Delete Income"
            ]
        )

        with tab1:

            with st.form("income_form"):

                amount = st.number_input(
                    "Amount",
                    min_value=0.0,
                    step=100.0
                )

                source = st.text_input("Income Source")

                entry_date = st.date_input(
                    "Date",
                    value=date.today()
                )

                submitted = st.form_submit_button("Add Income")

                if submitted:

                    if amount <= 0 or not source.strip():

                        st.error(
                            "Enter a valid amount and source."
                        )

                    else:

                        add_income(
                            user_id,
                            amount,
                            source.strip(),
                            entry_date.strftime("%Y-%m-%d")
                        )

                        st.success("Income added successfully!")
                        st.rerun()

        with tab2:

            st.subheader("Your Income Records")
            show_table(income_df)

            if not income_df.empty:

                st.download_button(
                    "Download Income CSV",
                    income_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    "income_records.csv",
                    "text/csv"
                )

        with tab3:

            if income_df.empty:

                st.info("No income records available.")

            else:

                options = {
                    f"ID {row.ID} - {row.Source} - "
                    f"{money(row.Amount)}": int(row.ID)
                    for row in income_df.itertuples()
                }

                selected = st.selectbox(
                    "Select income record",
                    list(options.keys())
                )

                if st.button("Delete Selected Income"):

                    delete_income(
                        user_id,
                        options[selected]
                    )

                    st.success("Income deleted successfully!")
                    st.rerun()


    # =================================================
    # 12. EXPENSES
    # =================================================

    elif page == "Expenses":

        st.title("💳 Expense Management")

        categories = [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Health",
            "Entertainment",
            "Bills",
            "Rent",
            "Other"
        ]

        tab1, tab2, tab3 = st.tabs(
            [
                "Add Expense",
                "View Expenses",
                "Delete Expense"
            ]
        )

        with tab1:

            with st.form("expense_form"):

                amount = st.number_input(
                    "Amount",
                    min_value=0.0,
                    step=100.0
                )

                category = st.selectbox(
                    "Category",
                    categories
                )

                entry_date = st.date_input(
                    "Date",
                    value=date.today()
                )

                submitted = st.form_submit_button("Add Expense")

                if submitted:

                    if amount <= 0:

                        st.error(
                            "Enter an amount greater than zero."
                        )

                    else:

                        add_expense(
                            user_id,
                            amount,
                            category,
                            entry_date.strftime("%Y-%m-%d")
                        )

                        st.success("Expense added successfully!")
                        st.rerun()

        with tab2:

            st.subheader("Your Expense Records")

            if expense_df.empty:

                st.info("No expenses recorded yet.")

            else:

                selected_category = st.selectbox(
                    "Filter by category",
                    ["All"] + categories
                )

                filtered = expense_df.copy()

                if selected_category != "All":

                    filtered = filtered[
                        filtered["Category"] == selected_category
                    ]

                show_table(filtered)

                st.download_button(
                    "Download Expense CSV",
                    filtered.to_csv(
                        index=False
                    ).encode("utf-8"),
                    "expense_records.csv",
                    "text/csv"
                )

        with tab3:

            if expense_df.empty:

                st.info("No expense records available.")

            else:

                options = {
                    f"ID {row.ID} - {row.Category} - "
                    f"{money(row.Amount)}": int(row.ID)
                    for row in expense_df.itertuples()
                }

                selected = st.selectbox(
                    "Select expense record",
                    list(options.keys())
                )

                if st.button("Delete Selected Expense"):

                    delete_expense(
                        user_id,
                        options[selected]
                    )

                    st.success("Expense deleted successfully!")
                    st.rerun()


    # =================================================
    # 13. BUDGETS
    # =================================================

    elif page == "Budgets":

        st.title("🎯 Budget Management")

        categories = [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Health",
            "Entertainment",
            "Bills",
            "Rent",
            "Other"
        ]

        tab1, tab2 = st.tabs(
            [
                "Add / Update Budget",
                "View / Delete Budgets"
            ]
        )

        with tab1:

            with st.form("budget_form"):

                category = st.selectbox(
                    "Category",
                    categories
                )

                amount = st.number_input(
                    "Budget Amount",
                    min_value=0.0,
                    step=100.0
                )

                selected_month = st.date_input(
                    "Choose month",
                    value=date.today().replace(day=1)
                )

                submitted = st.form_submit_button("Save Budget")

                if submitted:

                    if amount <= 0:

                        st.error("Enter a valid budget amount.")

                    else:

                        add_budget(
                            user_id,
                            category,
                            amount,
                            selected_month.strftime("%Y-%m")
                        )

                        st.success("Budget saved successfully!")
                        st.rerun()

        with tab2:

            st.subheader("Your Budgets")

            show_table(budget_df)

            if not budget_df.empty:

                options = {
                    f"{row.Category} - {row.Month} - "
                    f"{money(row.Amount)}": int(row.ID)
                    for row in budget_df.itertuples()
                }

                selected = st.selectbox(
                    "Select budget to delete",
                    list(options.keys())
                )

                if st.button("Delete Selected Budget"):

                    delete_budget(
                        user_id,
                        options[selected]
                    )

                    st.success("Budget deleted!")
                    st.rerun()


    # =================================================
    # 14. ANALYTICS & REPORTS
    # =================================================

    elif page == "Analytics & Reports":

        st.title("📈 Analytics & Reports")

        tab1, tab2, tab3 = st.tabs(
            [
                "Expense Analysis",
                "Monthly Report",
                "Yearly Report"
            ]
        )

        with tab1:

            st.subheader("Expense Category Analysis")

            if expense_df.empty:

                st.info("Add expenses to see your analysis.")

            else:

                category_totals = expense_df.groupby(
                    "Category"
                )["Amount"].sum().sort_values(
                    ascending=False
                )

                fig, ax = plt.subplots()

                category_totals.plot(
                    kind="pie",
                    autopct="%1.1f%%",
                    ax=ax
                )

                ax.set_ylabel("")
                ax.set_title("Expenses by Category")

                st.pyplot(fig)
                plt.close(fig)

                st.subheader("Total Spent by Category")

                st.bar_chart(category_totals)

        with tab2:

            st.subheader("Monthly Report")

            selected_month = st.date_input(
                "Choose report month",
                value=date.today().replace(day=1),
                key="monthly_report_date"
            )

            month_key = selected_month.strftime("%Y-%m")

            month_income = income_df[
                income_df["Date"].str[:7] == month_key
            ]["Amount"].sum()

            month_expense = expense_df[
                expense_df["Date"].str[:7] == month_key
            ]["Amount"].sum()

            month_balance = month_income - month_expense

            col1, col2, col3 = st.columns(3)

            col1.metric("Income", money(month_income))
            col2.metric("Expenses", money(month_expense))
            col3.metric("Balance", money(month_balance))

            report = pd.DataFrame({
                "Type": [
                    "Income",
                    "Expenses",
                    "Balance"
                ],
                "Amount": [
                    month_income,
                    month_expense,
                    month_balance
                ]
            })

            st.dataframe(
                report,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Monthly Report",
                report.to_csv(
                    index=False
                ).encode("utf-8"),
                f"monthly_report_{month_key}.csv",
                "text/csv"
            )

        with tab3:

            st.subheader("Yearly Report")

            selected_year = st.selectbox(
                "Choose year",
                list(range(date.today().year, 2019, -1))
            )

            yearly_income_df = income_df[
                income_df["Date"].str[:4] == str(selected_year)
            ]

            yearly_expense_df = expense_df[
                expense_df["Date"].str[:4] == str(selected_year)
            ]

            yearly_income = yearly_income_df["Amount"].sum()
            yearly_expense = yearly_expense_df["Amount"].sum()
            yearly_balance = yearly_income - yearly_expense

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Yearly Income",
                money(yearly_income)
            )

            col2.metric(
                "Yearly Expenses",
                money(yearly_expense)
            )

            col3.metric(
                "Yearly Balance",
                money(yearly_balance)
            )

            monthly_data = []

            for month_number in range(1, 13):

                month_key = (
                    f"{selected_year}-{month_number:02d}"
                )

                month_income = yearly_income_df[
                    yearly_income_df["Date"].str[:7] == month_key
                ]["Amount"].sum()

                month_expense = yearly_expense_df[
                    yearly_expense_df["Date"].str[:7] == month_key
                ]["Amount"].sum()

                monthly_data.append({
                    "Month": datetime(
                        selected_year,
                        month_number,
                        1
                    ).strftime("%b"),
                    "Income": month_income,
                    "Expenses": month_expense
                })

            monthly_df = pd.DataFrame(monthly_data)

            st.write("**Monthly Income vs Expenses**")

            st.line_chart(
                monthly_df.set_index("Month")
            )

            st.dataframe(
                monthly_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Yearly Report",
                monthly_df.to_csv(
                    index=False
                ).encode("utf-8"),
                f"yearly_report_{selected_year}.csv",
                "text/csv"
            )


    # =================================================
    # 15. SETTINGS
    # =================================================

    elif page == "Settings":

        st.title("⚙️ Settings")

        st.write(
            "Customise your ExpenseGuard preferences."
        )

        st.subheader("General Settings")

        language_options = [
            "English",
            "Malayalam",
            "Hindi"
        ]

        selected_language = st.selectbox(
            "Choose Language",
            language_options,
            index=language_options.index(
                st.session_state.language
            ),
            key="language_setting"
        )

        st.session_state.language = selected_language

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
                label
                for label, symbol in currency_options.items()
                if symbol == st.session_state.currency
            ),
            currency_labels[0]
        )

        selected_currency = st.selectbox(
            "Currency",
            currency_labels,
            index=currency_labels.index(
                current_currency_label
            ),
            key="currency_setting"
        )

        st.session_state.currency = (
            currency_options[selected_currency]
        )

        date_options = [
            "DD-MM-YYYY",
            "MM-DD-YYYY",
            "YYYY-MM-DD"
        ]

        st.session_state.date_format = st.selectbox(
            "Date Format",
            date_options,
            index=date_options.index(
                st.session_state.date_format
            ),
            key="date_format_setting"
        )

        st.divider()

        st.subheader("🎨 Colour Customisation")

        st.write(
            "Choose colours for your ExpenseGuard website."
        )

        colour_labels = {
            "background": "Website Background",
            "sidebar": "Sidebar Background",
            "card": "Cards and Boxes Background",
            "text": "Text Colour",
            "heading": "Heading Colour"
        }

        for colour_key, colour_label in colour_labels.items():

            st.color_picker(
                colour_label,
                key=f"colour_{colour_key}"
            )

        st.button(
            "Restore Default Colours",
            on_click=reset_colours,
            use_container_width=False
        )

        st.divider()

        st.subheader("Account Information")

        st.write(f"**Username:** {username}")

        st.write(
            "Your income, expenses and budgets are stored "
            "separately from other accounts."
        )

        st.subheader("About ExpenseGuard")

        st.write(
            "ExpenseGuard is a personal finance management "
            "application. It helps you track income, record "
            "expenses, create budgets, analyse spending and "
            "download reports."
        )


# =====================================================
# END OF EXPENSEGUARD
# =====================================================
