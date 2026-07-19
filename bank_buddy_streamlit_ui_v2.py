import json
import random
import string
from pathlib import Path
import streamlit as st


DATA_FILE = Path("data.json")


# =============================
# Data helpers
# =============================
def load_accounts() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_accounts(accounts: list[dict]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)


def generate_account_no(existing: set[str]) -> str:
    while True:
        letters = "".join(random.choices(string.ascii_uppercase, k=3))
        digits = "".join(random.choices(string.digits, k=3))
        special = random.choice("!@#$%^&*")
        parts = list(letters + digits + special)
        random.shuffle(parts)
        account_no = "".join(parts)
        if account_no not in existing:
            return account_no


def find_account(accounts: list[dict], account_no: str, pin: str) -> dict | None:
    for account in accounts:
        if account["AccountNo."] == account_no and str(account["Pin"]) == str(pin):
            return account
    return None


def money(value: int | float) -> str:
    return f"₹{value:,.0f}"


# =============================
# Validation helpers
# =============================
def validate_account_form(name: str, age: int, email: str, pin: str) -> str | None:
    if not name.strip():
        return "Name cannot be empty."
    if age < 18:
        return "User must be at least 18 years old."
    if "@" not in email or "." not in email:
        return "Please enter a valid email address."
    if not pin.isdigit() or len(pin) != 4:
        return "PIN must be exactly 4 digits."
    return None


def validate_amount(amount: int) -> str | None:
    if amount <= 0:
        return "Amount must be greater than 0."
    return None


# =============================
# Page setup
# =============================
st.set_page_config(
    page_title="Bank Buddy",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        :root {
            --bg: #f7f8fc;
            --card: rgba(255, 255, 255, 0.96);
            --card-border: rgba(148, 163, 184, 0.22);
            --text: #111827;
            --muted: #4b5563;
            --accent1: #7c3aed;
            --accent2: #ec4899;
            --accent3: #0f766e;
            --good: #047857;
            --warn: #b45309;
            --bad: #b91c1c;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(244, 114, 182, 0.13), transparent 26%),
                radial-gradient(circle at top right, rgba(96, 165, 250, 0.13), transparent 24%),
                linear-gradient(180deg, #ffffff 0%, var(--bg) 100%);
            color: var(--text);
        }

        .block-container {
            max-width: 1220px;
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3, h4, h5, h6, p, li, span, label, div {
            color: var(--text);
        }

        .hero {
            background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(247,248,252,0.95));
            border: 1px solid var(--card-border);
            border-radius: 28px;
            padding: 1.25rem 1.4rem;
            box-shadow: 0 18px 50px rgba(15, 23, 42, 0.08);
            margin-bottom: 1rem;
        }

        .hero h1 {
            margin: 0;
            font-size: 2.25rem;
            line-height: 1.05;
            color: #0f172a;
        }

        .hero p {
            margin: 0.35rem 0 0;
            color: var(--muted);
            font-size: 1rem;
        }

        .section-title {
            font-size: 1.08rem;
            font-weight: 800;
            margin: 0.3rem 0 0.5rem 0;
            color: #0f172a;
        }

        .soft-card {
            background: var(--card);
            border: 1px solid var(--card-border);
            border-radius: 22px;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.06);
            padding: 1rem;
        }

        .metric-wrap {
            background: rgba(255,255,255,0.96);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 0.8rem 1rem;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
        }

        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.98);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 0.8rem 1rem;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
        }

        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] span,
        div[data-testid="stMetric"] div {
            color: #111827 !important;
        }

        .stButton > button {
            border: none;
            border-radius: 14px;
            padding: 0.65rem 1rem;
            font-weight: 800;
            background: linear-gradient(135deg, var(--accent1), var(--accent2));
            color: #ffffff;
            box-shadow: 0 10px 20px rgba(124, 58, 237, 0.22);
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            filter: brightness(1.04);
        }

        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            border-radius: 12px !important;
            background: #ffffff !important;
            color: #111827 !important;
            border: 1px solid rgba(148, 163, 184, 0.45) !important;
        }

        .stSelectbox div[data-baseweb="select"] > div {
            border-radius: 12px !important;
            background: #ffffff !important;
            color: #111827 !important;
        }

        .stForm {
            background: rgba(255,255,255,0.9);
            border-radius: 22px;
            padding: 1rem;
            border: 1px solid var(--card-border);
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.05);
        }

        .chip {
            display: inline-block;
            padding: 0.32rem 0.7rem;
            border-radius: 999px;
            background: #eef2ff;
            border: 1px solid #c7d2fe;
            color: #3730a3;
            font-size: 0.82rem;
            font-weight: 700;
            margin: 0.18rem 0.28rem 0.18rem 0;
        }

        .account-box {
            background: rgba(255,255,255,0.98);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 0.95rem 1rem;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
            margin-top: 0.7rem;
        }

        .account-box strong {
            color: #0f172a;
        }

        code {
            background: #f1f5f9;
            color: #0f172a;
            padding: 0.15rem 0.35rem;
            border-radius: 8px;
        }

        .stAlert {
            border-radius: 16px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

accounts = load_accounts()
existing_numbers = {acc["AccountNo."] for acc in accounts}
total_balance = sum(int(acc.get("Balance", 0)) for acc in accounts)

st.sidebar.title("🏦 Bank Buddy")
st.sidebar.caption("A cute banking demo with a clean, readable UI")

page = st.sidebar.radio(
    "Menu",
    [
        "Home",
        "Create account",
        "Deposit",
        "Withdraw",
        "View details",
        "Update details",
        "Delete account",
    ],
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Live stats")
s1, s2 = st.sidebar.columns(2)
s1.metric("Accounts", len(accounts))
s2.metric("Funds", money(total_balance))
st.sidebar.markdown("---")
st.sidebar.caption("Stored locally in `data.json`.")


# =============================
# Screens
# =============================
if page == "Home":
    st.markdown(
        """
        <div class="hero">
            <h1>Bank Buddy ✨</h1>
            <p>Simple banking actions with a friendly interface and strong contrast.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total accounts", len(accounts))
    c2.metric("Total balance", money(total_balance))
    c3.metric("Security", "4-digit PIN")

    st.markdown('<div class="section-title">Features</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <span class="chip">Create account</span>
        <span class="chip">Deposit</span>
        <span class="chip">Withdraw</span>
        <span class="chip">View details</span>
        <span class="chip">Update profile</span>
        <span class="chip">Delete account</span>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Create an account first, then use the same account number and PIN to manage it safely."
    )

    st.markdown(
        '<div class="section-title">Recent accounts</div>', unsafe_allow_html=True
    )
    if accounts:
        for acc in accounts[-3:][::-1]:
            st.markdown(
                f"""
                <div class="account-box">
                    <strong>{acc['Name']}</strong><br>
                    Account No.: <code>{acc['AccountNo.']}</code><br>
                    Balance: {money(acc.get('Balance', 0))}<br>
                    Email: {acc.get('Email', '')}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.warning("No accounts yet. Use the sidebar to create the first one.")

elif page == "Create account":
    st.markdown(
        """
        <div class="hero">
            <h1>Create account 🌷</h1>
            <p>Enter the details below to make a new account.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("create_account_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        with col2:
            email = st.text_input("Email")
            pin = st.text_input("4-digit PIN", max_chars=4, type="password")

        submitted = st.form_submit_button("Create account")

    if submitted:
        error = validate_account_form(name, int(age), email, pin)
        if error:
            st.error(error)
        else:
            new_account = {
                "Name": name.strip(),
                "Age": int(age),
                "Email": email.strip(),
                "Pin": pin,
                "AccountNo.": generate_account_no(existing_numbers),
                "Balance": 0,
            }
            accounts.append(new_account)
            save_accounts(accounts)
            st.success("Account created successfully 🎉")
            st.code(f"Account No.: {new_account['AccountNo.']}")
            st.caption("Please save the account number and PIN carefully.")

elif page == "Deposit":
    st.markdown(
        """
        <div class="hero">
            <h1>Deposit money 💖</h1>
            <p>Add funds to a valid account.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("deposit_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account number")
            pin = st.text_input("PIN", type="password", max_chars=4)
        with col2:
            amount = st.number_input("Amount", min_value=1, step=100, value=100)

        submitted = st.form_submit_button("Deposit")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        else:
            error = validate_amount(int(amount))
            if error:
                st.error(error)
            else:
                account["Balance"] = int(account.get("Balance", 0)) + int(amount)
                save_accounts(accounts)
                st.success(f"Deposited {money(amount)} successfully.")
                st.metric("New balance", money(account["Balance"]))

elif page == "Withdraw":
    st.markdown(
        """
        <div class="hero">
            <h1>Withdraw money 🌸</h1>
            <p>Take out funds with balance protection.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("withdraw_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account number")
            pin = st.text_input("PIN", type="password", max_chars=4)
        with col2:
            amount = st.number_input("Amount", min_value=1, step=100, value=100)

        submitted = st.form_submit_button("Withdraw")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        else:
            amount = int(amount)
            if amount <= 0:
                st.error("Amount must be greater than 0.")
            elif amount > int(account.get("Balance", 0)):
                st.error("Not enough balance.")
            else:
                account["Balance"] = int(account.get("Balance", 0)) - amount
                save_accounts(accounts)
                st.success(f"Withdrawn {money(amount)} successfully.")
                st.metric("Remaining balance", money(account["Balance"]))

elif page == "View details":
    st.markdown(
        """
        <div class="hero">
            <h1>View details 🔐</h1>
            <p>Log in to inspect account information.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("view_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account number")
        with col2:
            pin = st.text_input("PIN", type="password", max_chars=4)

        submitted = st.form_submit_button("View details")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Name", account["Name"])
            c2.metric("Balance", money(account.get("Balance", 0)))
            c3.metric("Age", account["Age"])

            st.markdown("### Full account record")
            st.json(account)

elif page == "Update details":
    st.markdown(
        """
        <div class="hero">
            <h1>Update details ✨</h1>
            <p>Change name, email, or PIN without affecting balance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("update_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account number")
            pin = st.text_input("Current PIN", type="password", max_chars=4)
        with col2:
            new_name = st.text_input("New name (optional)")
            new_email = st.text_input("New email (optional)")
        new_pin = st.text_input(
            "New 4-digit PIN (optional)", type="password", max_chars=4
        )

        submitted = st.form_submit_button("Update")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        else:
            if new_name.strip():
                account["Name"] = new_name.strip()

            if new_email.strip():
                if "@" not in new_email or "." not in new_email:
                    st.error("Please enter a valid new email address.")
                    st.stop()
                account["Email"] = new_email.strip()

            if new_pin.strip():
                if not new_pin.isdigit() or len(new_pin) != 4:
                    st.error("New PIN must be exactly 4 digits.")
                    st.stop()
                account["Pin"] = new_pin

            save_accounts(accounts)
            st.success("Details updated successfully 🌷")
            st.json(account)

elif page == "Delete account":
    st.markdown(
        """
        <div class="hero">
            <h1>Delete account 🥺</h1>
            <p>This action is permanent and cannot be undone.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("delete_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account number")
        with col2:
            pin = st.text_input("PIN", type="password", max_chars=4)
        confirm = st.checkbox("I understand this will permanently delete the account")
        submitted = st.form_submit_button("Delete account")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        elif not confirm:
            st.warning("Please confirm the deletion first.")
        else:
            accounts.remove(account)
            save_accounts(accounts)
            st.success("Account deleted successfully.")
            st.balloons()
