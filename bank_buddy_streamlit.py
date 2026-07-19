import json
import random
import string
from pathlib import Path

import streamlit as st


DATA_FILE = Path("data.json")


# -----------------------------
# Storage helpers
# -----------------------------
def load_accounts() -> list[dict]:
    """Load accounts from JSON file safely."""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []
    except Exception:
        return []


def save_accounts(accounts: list[dict]) -> None:
    """Persist accounts to JSON file."""
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)


def generate_account_no(existing: set[str]) -> str:
    """Generate a unique account number."""
    chars = string.ascii_uppercase + string.digits + "!@#$%^&*"
    while True:
        parts = [
            "".join(random.choices(string.ascii_uppercase, k=3)),
            "".join(random.choices(string.digits, k=3)),
            random.choice("!@#$%^&*"),
        ]
        account_no = "".join(parts)
        account_no_list = list(account_no)
        random.shuffle(account_no_list)
        final_no = "".join(account_no_list)

        if final_no not in existing:
            return final_no


def find_account(accounts: list[dict], account_no: str, pin: str) -> dict | None:
    """Return the matching account dict or None."""
    for account in accounts:
        if account["AccountNo."] == account_no and str(account["Pin"]) == str(pin):
            return account
    return None


def money(value: int | float) -> str:
    return f"₹{value:,.0f}"


# -----------------------------
# Validation helpers
# -----------------------------
def validate_account_form(name: str, age: int, email: str, pin: str) -> str | None:
    if not name.strip():
        return "Name cannot be empty."
    if age < 18:
        return "You must be at least 18 years old."
    if "@" not in email or "." not in email:
        return "Please enter a valid email address."
    if not pin.isdigit() or len(pin) != 4:
        return "PIN must be exactly 4 digits."
    return None


def validate_amount(amount: int) -> str | None:
    if amount <= 0:
        return "Amount must be greater than 0."
    return None


# -----------------------------
# Streamlit setup
# -----------------------------
st.set_page_config(
    page_title="Bank Buddy",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            background:
                radial-gradient(circle at top left, #ffe8f1 0%, transparent 28%),
                radial-gradient(circle at top right, #e6f7ff 0%, transparent 22%),
                linear-gradient(180deg, #fffdfc 0%, #f7f7ff 100%);
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }

        .hero {
            background: linear-gradient(135deg, rgba(255,255,255,0.85), rgba(255,247,251,0.75));
            border: 1px solid rgba(255,255,255,0.75);
            border-radius: 28px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 18px 50px rgba(96, 77, 121, 0.10);
            backdrop-filter: blur(10px);
            margin-bottom: 1rem;
        }

        .hero h1 {
            margin: 0;
            font-size: 2.2rem;
            line-height: 1.1;
        }

        .hero p {
            margin: 0.35rem 0 0;
            font-size: 1rem;
            color: #5e5e73;
        }

        .soft-card {
            background: rgba(255,255,255,0.8);
            border: 1px solid rgba(255,255,255,0.8);
            border-radius: 22px;
            padding: 1rem 1rem 0.9rem 1rem;
            box-shadow: 0 12px 28px rgba(42, 41, 61, 0.08);
        }

        .small-label {
            font-size: 0.86rem;
            color: #7a7a8c;
            margin-bottom: 0.2rem;
        }

        .stButton > button {
            border: none;
            border-radius: 14px;
            padding: 0.6rem 1rem;
            font-weight: 700;
            background: linear-gradient(135deg, #ff77aa, #8b5cf6);
            color: white;
            box-shadow: 0 10px 20px rgba(139, 92, 246, 0.25);
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            filter: brightness(1.02);
        }

        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.85);
            border-radius: 18px;
            padding: 0.8rem 1rem;
            box-shadow: 0 10px 22px rgba(42, 41, 61, 0.06);
            border: 1px solid rgba(255,255,255,0.75);
        }

        .stTextInput input, .stNumberInput input, .stTextArea textarea {
            border-radius: 12px !important;
        }

        .badge {
            display: inline-block;
            background: #fff1f8;
            border: 1px solid #ffd0e3;
            color: #c0266c;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            margin-right: 0.4rem;
            margin-bottom: 0.3rem;
        }

        .info-box {
            background: linear-gradient(135deg, rgba(255,255,255,0.82), rgba(247,249,255,0.92));
            border: 1px solid rgba(223,227,255,0.8);
            border-radius: 18px;
            padding: 0.9rem 1rem;
            margin-top: 0.6rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

accounts = load_accounts()
account_numbers = {acc["AccountNo."] for acc in accounts}

st.sidebar.title("🏦 Bank Buddy")
st.sidebar.caption("Cute, modern banking demo")

page = st.sidebar.radio(
    "Navigate",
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

with st.sidebar:
    st.markdown("---")
    st.markdown("**Quick stats**")
    c1, c2 = st.columns(2)
    c1.metric("Accounts", len(accounts))
    total_balance = sum(int(acc.get("Balance", 0)) for acc in accounts)
    c2.metric("Funds", money(total_balance))
    st.markdown("---")
    st.caption("Demo app using local JSON storage.")


# -----------------------------
# Pages
# -----------------------------
if page == "Home":
    st.markdown(
        """
        <div class="hero">
            <h1>Bank Buddy ✨</h1>
            <p>A cute, simple banking app with account creation, deposits, withdrawals, updates, and deletion.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total accounts", len(accounts))
    col2.metric("Total balance", money(total_balance))
    col3.metric("Secure PIN login", "4 digits")

    st.markdown("### What you can do")
    st.markdown(
        """
        <span class="badge">Create account</span>
        <span class="badge">Deposit money</span>
        <span class="badge">Withdraw money</span>
        <span class="badge">View details</span>
        <span class="badge">Edit profile</span>
        <span class="badge">Delete account</span>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Tip: create an account first, then use the same account number and PIN to manage it."
    )

    if accounts:
        st.markdown("### Latest accounts")
        for acc in accounts[-3:][::-1]:
            st.markdown(
                f"""
                <div class="info-box">
                    <strong>{acc['Name']}</strong><br>
                    Account No.: <code>{acc['AccountNo.']}</code><br>
                    Balance: {money(acc.get('Balance', 0))}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.warning("No accounts yet. Create your first one from the sidebar.")

elif page == "Create account":
    st.markdown(
        '<div class="hero"><h1>Create account 🌷</h1><p>Fast setup with a cute, clean form.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("create_account_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            email = st.text_input("Email")
        with col2:
            pin = st.text_input("4-digit PIN", max_chars=4, type="password")
            st.caption(
                "Your PIN is stored locally in this demo. For real projects, hash it instead."
            )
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
                "AccountNo.": generate_account_no(account_numbers),
                "Balance": 0,
            }
            accounts.append(new_account)
            save_accounts(accounts)
            st.success("Account created successfully 🎉")
            st.code(f"Account No.: {new_account['AccountNo.']}", language=None)
            st.write("Please save your account number safely.")

elif page == "Deposit":
    st.markdown(
        '<div class="hero"><h1>Deposit money 💖</h1><p>Add money to an existing account.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("deposit_form"):
        account_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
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
        '<div class="hero"><h1>Withdraw money 🌸</h1><p>Take money out safely with validation.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("withdraw_form"):
        account_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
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
        '<div class="hero"><h1>View details 🔐</h1><p>Check account information after login.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("view_form"):
        account_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("View details")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        else:
            c1, c2 = st.columns(2)
            c1.metric("Name", account["Name"])
            c2.metric("Balance", money(account.get("Balance", 0)))

            st.markdown("#### Full account details")
            st.json(account)

elif page == "Update details":
    st.markdown(
        '<div class="hero"><h1>Update details ✨</h1><p>Edit your profile without touching balance or account number.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("update_form"):
        account_no = st.text_input("Account number")
        pin = st.text_input("Current PIN", type="password", max_chars=4)
        new_name = st.text_input("New name (optional)")
        new_email = st.text_input("New email (optional)")
        new_pin = st.text_input(
            "New 4-digit PIN (optional)", max_chars=4, type="password"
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
        '<div class="hero"><h1>Delete account 🥺</h1><p>This action is permanent.</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("delete_form"):
        account_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        confirm = st.checkbox("I understand this cannot be undone")
        submitted = st.form_submit_button("Delete account")

    if submitted:
        account = find_account(accounts, account_no.strip(), pin.strip())
        if not account:
            st.error("Account not found or PIN is incorrect.")
        elif not confirm:
            st.warning("Please confirm deletion first.")
        else:
            accounts.remove(account)
            save_accounts(accounts)
            st.success("Account deleted successfully.")
            st.balloons()
