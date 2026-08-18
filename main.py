import streamlit as st
import csv
from datetime import datetime


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Banking Fraud Detection",
    page_icon="🏦",
    layout="wide"
)


# ============================================================
# TRANSACTION CLASS
# ============================================================

class Transaction:

    def __init__(
        self,
        transaction_id,
        account_id,
        date,
        amount,
        transaction_type,
        location
    ):
        self.transaction_id = transaction_id
        self.account_id = account_id
        self.date = date
        self.amount = float(amount)
        self.transaction_type = transaction_type
        self.location = location

        self.status = "Normal"
        self.reason = "No suspicious activity"


# ============================================================
# ACCOUNT CLASS
# ============================================================

class Account:

    def __init__(self, account_id):
        self.account_id = account_id
        self.transactions = []

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def total_spending(self):
        total = 0

        for transaction in self.transactions:
            total += transaction.amount

        return total


# ============================================================
# FRAUD DETECTOR CLASS
# ============================================================

class FraudDetector:

    def __init__(self):
        self.suspicious_transactions = []

    def validate_transaction(self, transaction):

        if transaction.amount <= 0:
            return False

        if transaction.account_id.strip() == "":
            return False

        if transaction.date.strip() == "":
            return False

        if transaction.transaction_type.strip() == "":
            return False

        if transaction.location.strip() == "":
            return False

        return True

    def detect_fraud(self, transactions):

        self.suspicious_transactions = []

        account_count = {}
        account_locations = {}

        # Count transactions by account
        for transaction in transactions:

            account = transaction.account_id

            if account not in account_count:
                account_count[account] = 0

            account_count[account] += 1

        # Store locations by account
        for transaction in transactions:

            account = transaction.account_id
            location = transaction.location

            if account not in account_locations:
                account_locations[account] = set()

            account_locations[account].add(location)

        # Apply fraud rules
        for transaction in transactions:

            reasons = []

            # Rule 1: Large transaction
            if transaction.amount > 50000:

                reasons.append(
                    "Large Transaction"
                )

            # Rule 2: Frequent transactions
            if account_count[
                transaction.account_id
            ] > 5:

                reasons.append(
                    "Frequent Transactions"
                )

            # Rule 3: Multiple locations
            if len(
                account_locations[
                    transaction.account_id
                ]
            ) > 2:

                reasons.append(
                    "Multiple Locations"
                )

            # Set status
            if len(reasons) > 0:

                transaction.status = "Suspicious"

                transaction.reason = ", ".join(
                    reasons
                )

                self.suspicious_transactions.append(
                    transaction
                )

            else:

                transaction.status = "Normal"

                transaction.reason = (
                    "No suspicious activity"
                )

    def generate_alerts(self):

        alerts = []

        for transaction in self.suspicious_transactions:

            alert = (
                "🚨 "
                + transaction.transaction_id
                + " | Account: "
                + transaction.account_id
                + " | Amount: ₹"
                + "{:,.2f}".format(
                    transaction.amount
                )
                + " | Reason: "
                + transaction.reason
            )

            alerts.append(alert)

        return alerts


# ============================================================
# LOAD TRANSACTIONS FROM CSV
# ============================================================

def load_transactions():

    transactions = []

    try:

        with open(
            "transactions.csv",
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                transaction = Transaction(
                    row["transaction_id"],
                    row["account_id"],
                    row["date"],
                    row["amount"],
                    row["transaction_type"],
                    row["location"]
                )

                transactions.append(
                    transaction
                )

    except FileNotFoundError:

        st.error(
            "transactions.csv file not found. "
            "Keep transactions.csv in the same folder as app.py."
        )

        st.stop()

    return transactions


# ============================================================
# SESSION STATE
# ============================================================

if "transactions" not in st.session_state:

    st.session_state.transactions = (
        load_transactions()
    )


transactions = st.session_state.transactions


# ============================================================
# FRAUD DETECTION
# ============================================================

fraud_detector = FraudDetector()

fraud_detector.detect_fraud(
    transactions
)


# ============================================================
# STATISTICS
# ============================================================

total_transactions = len(
    transactions
)

total_amount = 0

normal_count = 0

suspicious_count = 0

customer_spending = {}

transaction_types = {}

locations = {}


for transaction in transactions:

    total_amount += transaction.amount

    # Customer spending
    account = transaction.account_id

    if account not in customer_spending:

        customer_spending[account] = 0

    customer_spending[account] += (
        transaction.amount
    )

    # Transaction types
    transaction_type = (
        transaction.transaction_type
    )

    if transaction_type not in transaction_types:

        transaction_types[
            transaction_type
        ] = 0

    transaction_types[
        transaction_type
    ] += 1

    # Locations
    location = transaction.location

    if location not in locations:

        locations[location] = 0

    locations[location] += 1

    # Status
    if transaction.status == "Suspicious":

        suspicious_count += 1

    else:

        normal_count += 1


# ============================================================
# TOTAL ACCOUNTS
# ============================================================

total_accounts = len(
    set(
        transaction.account_id
        for transaction in transactions
    )
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title(
    "🏦 Banking System"
)


page = st.sidebar.radio(
    "Select Page",
    [
        "📊 Dashboard",
        "💳 Transactions",
        "🚨 Fraud Alerts",
        "👤 Customer Analysis",
        "➕ Add Transaction"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if page == "📊 Dashboard":

    st.title(
        "🏦 Banking Fraud Detection System"
    )

    st.write(
        "Monitor transactions and identify "
        "suspicious banking activities."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Total Transactions",
            total_transactions
        )

    with col2:

        st.metric(
            "Total Amount",
            "₹{:,.0f}".format(
                total_amount
            )
        )

    with col3:

        st.metric(
            "Suspicious Transactions",
            suspicious_count
        )

    with col4:

        st.metric(
            "Total Accounts",
            total_accounts
        )

    st.divider()

    # --------------------------------------------------------
    # STATUS CHART
    # --------------------------------------------------------

    st.subheader(
        "Transaction Status"
    )

    status_data = {
        "Normal": normal_count,
        "Suspicious": suspicious_count
    }

    st.bar_chart(
        status_data
    )

    # --------------------------------------------------------
    # TRANSACTION TYPE CHART
    # --------------------------------------------------------

    st.subheader(
        "Transaction Types"
    )

    st.bar_chart(
        transaction_types
    )

    # --------------------------------------------------------
    # LOCATION CHART
    # --------------------------------------------------------

    st.subheader(
        "Transactions by Location"
    )

    st.bar_chart(
        locations
    )


# ============================================================
# TRANSACTIONS
# ============================================================

elif page == "💳 Transactions":

    st.title(
        "💳 All Transactions"
    )

    search = st.text_input(
        "🔍 Search by Transaction ID or Account ID"
    )

    status_filter = st.selectbox(
        "📌 Filter by Status",
        [
            "All",
            "Normal",
            "Suspicious"
        ]
    )

    displayed_count = 0

    for transaction in transactions:

        # Search filter
        if search:

            search_text = search.lower()

            if (
                search_text
                not in transaction.transaction_id.lower()
                and
                search_text
                not in transaction.account_id.lower()
            ):

                continue

        # Status filter
        if status_filter != "All":

            if transaction.status != status_filter:

                continue

        displayed_count += 1

        st.subheader(
            transaction.transaction_id
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.write(
                "**Account ID**"
            )

            st.write(
                transaction.account_id
            )

        with col2:

            st.write(
                "**Amount**"
            )

            st.write(
                "₹{:,.2f}".format(
                    transaction.amount
                )
            )

        with col3:

            st.write(
                "**Transaction Type**"
            )

            st.write(
                transaction.transaction_type
            )

        with col4:

            st.write(
                "**Status**"
            )

            if transaction.status == "Suspicious":

                st.error(
                    "🚨 Suspicious"
                )

            else:

                st.success(
                    "✅ Normal"
                )

        st.write(
            "**Date:** "
            + transaction.date
        )

        st.write(
            "**Location:** 📍 "
            + transaction.location
        )

        st.write(
            "**Reason:** "
            + transaction.reason
        )

        st.divider()

    if displayed_count == 0:

        st.info(
            "No transactions found."
        )


# ============================================================
# FRAUD ALERTS
# ============================================================

elif page == "🚨 Fraud Alerts":

    st.title(
        "🚨 Fraud Alerts"
    )

    alerts = fraud_detector.generate_alerts()

    if len(alerts) == 0:

        st.success(
            "No suspicious transactions detected."
        )

    else:

        st.error(
            str(len(alerts))
            + " suspicious transaction(s) found."
        )

        for alert in alerts:

            st.warning(
                alert
            )


# ============================================================
# CUSTOMER ANALYSIS
# ============================================================

elif page == "👤 Customer Analysis":

    st.title(
        "👤 Customer Spending Analysis"
    )

    sorted_customers = sorted(
        customer_spending.items(),
        key=lambda x: x[1],
        reverse=True
    )

    for account, amount in sorted_customers:

        st.write(
            "**"
            + account
            + "** → ₹"
            + "{:,.2f}".format(
                amount
            )
        )

        maximum = max(
            customer_spending.values()
        )

        if maximum > 0:

            progress = (
                amount / maximum
            )

            st.progress(
                progress
            )


# ============================================================
# ADD TRANSACTION
# ============================================================

elif page == "➕ Add Transaction":

    st.title(
        "➕ Add New Transaction"
    )

    with st.form(
        "transaction_form"
    ):

        account_id = st.text_input(
            "Account ID",
            "ACC1001"
        )

        amount = st.number_input(
            "Amount",
            min_value=1.0,
            value=5000.0,
            step=500.0
        )

        transaction_type = st.selectbox(
            "Transaction Type",
            [
                "UPI",
                "ATM Withdrawal",
                "Online Payment",
                "Credit Card",
                "Debit Card",
                "Bank Transfer"
            ]
        )

        location = st.selectbox(
            "Location",
            [
                "Mumbai",
                "Pune",
                "Delhi",
                "Bangalore",
                "Hyderabad",
                "Chennai",
                "Nagpur",
                "Nashik",
                "Kolkata",
                "Aurangabad"
            ]
        )

        transaction_date = st.date_input(
            "Transaction Date"
        )

        submit = st.form_submit_button(
            "➕ Add Transaction"
        )

    if submit:

        if account_id.strip() == "":

            st.error(
                "Account ID is required."
            )

        else:

            new_id = (
                "TXN"
                + str(
                    len(
                        st.session_state.transactions
                    ) + 1
                ).zfill(4)
            )

            new_transaction = Transaction(
                new_id,
                account_id.upper(),
                transaction_date.strftime(
                    "%Y-%m-%d"
                ),
                amount,
                transaction_type,
                location
            )

            if fraud_detector.validate_transaction(
                new_transaction
            ):

                st.session_state.transactions.append(
                    new_transaction
                )

                st.success(
                    "Transaction "
                    + new_id
                    + " added successfully!"
                )

                st.rerun()

            else:

                st.error(
                    "Invalid transaction details."
                )


# ============================================================
# FRAUD REPORT
# ============================================================

st.sidebar.divider()

report = (
    "BANKING FRAUD DETECTION REPORT\n"
)

report += (
    "=" * 60
    + "\n\n"
)

report += (
    "Generated: "
    + datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    + "\n"
)

report += (
    "Total Transactions: "
    + str(total_transactions)
    + "\n"
)

report += (
    "Suspicious Transactions: "
    + str(suspicious_count)
    + "\n"
)

report += (
    "Normal Transactions: "
    + str(normal_count)
    + "\n"
)

report += (
    "Total Accounts: "
    + str(total_accounts)
    + "\n"
)

report += (
    "Total Amount: ₹"
    + "{:,.2f}".format(
        total_amount
    )
    + "\n\n"
)

report += (
    "=" * 60
    + "\n\n"
)


for transaction in (
    fraud_detector.suspicious_transactions
):

    report += (
        "Transaction ID: "
        + transaction.transaction_id
        + "\n"
    )

    report += (
        "Account ID: "
        + transaction.account_id
        + "\n"
    )

    report += (
        "Date: "
        + transaction.date
        + "\n"
    )

    report += (
        "Amount: ₹"
        + "{:,.2f}".format(
            transaction.amount
        )
        + "\n"
    )

    report += (
        "Transaction Type: "
        + transaction.transaction_type
        + "\n"
    )

    report += (
        "Location: "
        + transaction.location
        + "\n"
    )

    report += (
        "Reason: "
        + transaction.reason
        + "\n"
    )

    report += (
        "-" * 60
        + "\n"
    )


# ============================================================
# DOWNLOAD REPORT
# ============================================================

st.sidebar.download_button(
    "⬇️ Download Fraud Report",
    data=report,
    file_name="fraud_report.txt",
    mime="text/plain"
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "🏦 Banking Fraud Detection System | "
    "Python + OOP + CSV + Streamlit"
)
