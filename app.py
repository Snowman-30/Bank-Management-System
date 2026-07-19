import streamlit as st
import json
import random
import string
from pathlib import Path

class Bank:
    database = "data.json"

    def __init__(self):
        self.load_data()

    def load_data(self):
        """Loads data from JSON file into session state."""
        if Path(self.database).exists():
            with open(self.database, "r") as fs:
                try:
                    st.session_state.dummydata = json.load(fs)
                except json.JSONDecodeError:
                    st.session_state.dummydata = []
        else:
            st.session_state.dummydata = []

    def _save_data(self):
        """Writes the current session data to the JSON file."""
        with open(self.database, "w") as fs:
            json.dump(st.session_state.dummydata, fs, indent=4)

    def _generate_account_id(self):
        chars = random.choices(string.ascii_letters, k=3) + \
                random.choices(string.digits, k=3) + \
                random.choices("!@#$%^&*", k=1)
        random.shuffle(chars)
        return "".join(chars)

    def find_user(self, acc_num, pin):
        """Finds a user. Returns the dict if found, else None."""
        # Using next() is cleaner than a list comprehension [0]
        return next((user for user in st.session_state.dummydata 
                     if user["AccountNo."] == acc_num and user["Pin"] == pin), None)

    def create_account(self, name, age, email, pin):
        if age < 18:
            return False, "You must be 18 or older to create an account."
        if len(str(pin)) != 4:
            return False, "PIN must be exactly 4 digits."
        
        new_user = {
            "Name": name,
            "Age": age,
            "Email": email,
            "Pin": pin,
            "AccountNo.": self._generate_account_id(),
            "Balance": 0,
        }
        st.session_state.dummydata.append(new_user)
        self._save_data()
        return True, new_user

    def update_balance(self, user, amount):
        user["Balance"] += amount
        self._save_data()
        return user["Balance"]

# --- STREAMLIT UI ---
st.set_page_config(page_title="Python Digital Bank", page_icon="💰")
bank = Bank()

st.title("🏦 Digital Banking Portal")

menu = ["Create Account", "Deposit", "Withdraw", "Account Details", "Update Info", "Delete Account"]
choice = st.sidebar.selectbox("Select an Action", menu)

# --- 1. CREATE ACCOUNT ---
if choice == "Create Account":
    st.subheader("Open a New Account")
    with st.form("create_form"):
        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=0, max_value=120)
        email = st.text_input("Email Address")
        pin = st.number_input("Set 4-Digit PIN", min_value=1000, max_value=9999)
        submitted = st.form_submit_button("Register")
        
        if submitted:
            success, result = bank.create_account(name, age, email, pin)
            if success:
                st.success(f"Account created! Your Account Number is: {result['AccountNo.']}")
                st.balloons()
            else:
                st.error(result)

# --- 2. DEPOSIT / 3. WITHDRAW ---
elif choice in ["Deposit", "Withdraw"]:
    st.subheader(f"{choice} Funds")
    acc_num = st.text_input("Account Number")
    pin = st.number_input("PIN", min_value=0, max_value=9999)
    amount = st.number_input("Amount", min_value=0)
    
    if st.button("Confirm Transaction"):
        user = bank.find_user(acc_num, pin)
        if user:
            if choice == "Deposit":
                new_bal = bank.update_balance(user, amount)
                st.success(f"Deposited ${amount}. New Balance: ${new_bal}")
            else: # Withdraw
                if user["Balance"] >= amount:
                    new_bal = bank.update_balance(user, -amount)
                    st.success(f"Withdrew ${amount}. New Balance: ${new_bal}")
                else:
                    st.error("Insufficient Funds!")
        else:
            st.error("Invalid Account Number or PIN.")

# --- 4. DETAILS ---
elif choice == "Account Details":
    st.subheader("View Account Information")
    acc_num = st.text_input("Account Number")
    pin = st.number_input("PIN", min_value=0, max_value=9999)
    
    if st.button("Fetch Details"):
        user = bank.find_user(acc_num, pin)
        if user:
            st.table(user.items()) # Displays dict nicely
        else:
            st.error("Account not found.")

# --- 5. UPDATE INFO ---
elif choice == "Update Info":
    st.subheader("Update Profile")
    acc_num = st.text_input("Account Number")
    pin = st.number_input("Current PIN", min_value=0, max_value=9999)
    
    user = bank.find_user(acc_num, pin)
    if user:
        new_name = st.text_input("New Name", value=user["Name"])
        new_email = st.text_input("New Email", value=user["Email"])
        if st.button("Save Changes"):
            user["Name"] = new_name
            user["Email"] = new_email
            bank._save_data()
            st.success("Information updated!")

# --- 6. DELETE ---
elif choice == "Delete Account":
    st.subheader("Close Account")
    acc_num = st.text_input("Account Number")
    pin = st.number_input("PIN", min_value=0, max_value=9999)
    confirm = st.checkbox("I understand this action is permanent.")
    
    if st.button("Delete My Account"):
        if confirm:
            user = bank.find_user(acc_num, pin)
            if user:
                st.session_state.dummydata.remove(user)
                bank._save_data()
                st.warning("Account Deleted.")
            else:
                st.error("Invalid Credentials.")
        else:
            st.info("Please check the confirmation box.")