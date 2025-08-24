import streamlit as st
import matplotlib.pyplot as plt
from collections import Counter

# -----------------------------
# Initialize session state
# -----------------------------
if "apartments" not in st.session_state:
    st.session_state.apartments = {
        "Studio": {"rate": 100, "capacity": 2},
        "1-Bedroom": {"rate": 150, "capacity": 3},
        "2-Bedroom": {"rate": 200, "capacity": 4},
    }

if "supplementary_items" not in st.session_state:
    st.session_state.supplementary_items = {
        "Car Park": {"price": 10},
        "Breakfast": {"price": 15},
        "Toothpaste": {"price": 2},
        "Extra Bed": {"price": 20},
    }

if "guests" not in st.session_state:
    st.session_state.guests = {}

if "booking_history" not in st.session_state:
    st.session_state.booking_history = {}

st.set_page_config(
    page_title="🏨 Booking & Rewards System",
    page_icon="⭐",
    layout="wide"
)

# -----------------------------
# Dashboard Page
# -----------------------------
def dashboard_page():
    st.title("📊 Booking Dashboard")

    total_revenue = 0
    total_rewards = 0
    apartment_counter = Counter()
    item_counter = Counter()

    for guest, orders in st.session_state.booking_history.items():
        for order in orders:
            total_revenue += order["total_cost"]
            total_rewards += order["earned_rewards"]
            for item, qty in order["items"]:
                if item in st.session_state.apartments:
                    apartment_counter[item] += qty
                else:
                    item_counter[item] += qty

    # KPI cards
    kpi1, kpi2 = st.columns(2)
    with kpi1:
        st.markdown(
            f"""
            <div style=padding:20px; border-radius:15px; text-align:center;">
                <h3>💰 Total Revenue</h3>
                <h2 style="color:#008000;">${total_revenue:.2f}</h2>
            </div>
            """, unsafe_allow_html=True
        )
    with kpi2:
        st.markdown(
            f"""
            <div style="padding:20px; border-radius:15px; text-align:center;">
                <h3>⭐ Reward Points Given</h3>
                <h2 style="color:#ff9900;">{total_rewards}</h2>
            </div>
            """, unsafe_allow_html=True
        )

    st.markdown("---")

    # Apartment chart
    if apartment_counter:
        st.subheader("🏨 Most Booked Apartments")
        fig, ax = plt.subplots(figsize=(6,4))
        ax.bar(apartment_counter.keys(), apartment_counter.values(), color="#4CAF50")
        ax.set_ylabel("Bookings")
        ax.set_title("Apartment Popularity", fontsize=12, fontweight="bold")
        st.pyplot(fig)
    else:
        st.info("No apartment bookings yet.")

    # Supplementary items chart
    if item_counter:
        st.subheader("🛎️ Most Used Supplementary Items")
        fig, ax = plt.subplots(figsize=(6,4))
        ax.bar(item_counter.keys(), item_counter.values(), color="#FF9800")
        ax.set_ylabel("Times Ordered")
        ax.set_title("Supplementary Item Usage", fontsize=12, fontweight="bold")
        st.pyplot(fig)
    else:
        st.info("No supplementary items used yet.")

# -----------------------------
# Booking Page
# -----------------------------
def booking_page():
    st.title("📝 Book a Stay")

    guest_name = st.text_input("Guest Name")
    nights = st.number_input("Number of Nights", min_value=1, value=1)

    apartment = st.selectbox("Select Apartment", list(st.session_state.apartments.keys()))
    num_guests = st.number_input("Number of Guests", min_value=1, value=1)

    st.subheader("➕ Add Supplementary Items")
    order_items = []
    for item, details in st.session_state.supplementary_items.items():
        qty = st.number_input(f"{item} (${details['price']})", min_value=0, value=0, key=item)
        if qty > 0:
            order_items.append((item, qty))

    redeem = st.checkbox("Redeem Reward Points? (100 pts = $10 discount)")

    if st.button("Confirm Booking"):
        if guest_name == "":
            st.error("Please enter guest name")
            return

        # Calculate cost
        apt_details = st.session_state.apartments[apartment]
        base_cost = apt_details["rate"] * nights
        supp_cost = sum(st.session_state.supplementary_items[item]["price"] * qty for item, qty in order_items)
        total_cost = base_cost + supp_cost

        # Reward redemption
        earned_rewards = total_cost
        if redeem:
            points = st.session_state.guests.get(guest_name, {}).get("points", 0)
            discount = (points // 100) * 10
            total_cost = max(0, total_cost - discount)
            st.session_state.guests[guest_name]["points"] = points % 100

        # Save booking
        order_record = {
            "items": [(apartment, 1)] + order_items,
            "total_cost": total_cost,
            "earned_rewards": earned_rewards
        }

        st.session_state.booking_history.setdefault(guest_name, []).append(order_record)
        st.session_state.guests.setdefault(guest_name, {"points": 0})
        st.session_state.guests[guest_name]["points"] += earned_rewards

        # Styled receipt
        st.success("✅ Booking confirmed!")
        st.markdown(
            f"""
            <div style="background:#f9f9f9; padding:20px; border-radius:10px; border:1px solid #ddd;">
                <h3>🧾 Booking Receipt</h3>
                <p><b>Guest:</b> {guest_name}</p>
                <p><b>Apartment:</b> {apartment} for {nights} night(s)</p>
                <p><b>Supplementary Items:</b> {order_items if order_items else "None"}</p>
                <p><b>Total Cost:</b> ${total_cost:.2f}</p>
                <p><b>Rewards Earned:</b> {earned_rewards} pts</p>
            </div>
            """, unsafe_allow_html=True
        )

# -----------------------------
# Apartments Page
# -----------------------------
def apartments_page():
    st.title("🏨 Manage Apartments")

    if st.session_state.apartments:
        st.subheader("Available Apartments")
        apt_data = [
            {"Apartment": name, "Rate ($/night)": details["rate"], "Capacity": details["capacity"]}
            for name, details in st.session_state.apartments.items()
        ]
        st.table(apt_data)
    else:
        st.info("No apartments added yet.")

    with st.form("add_apartment"):
        name = st.text_input("Apartment Name")
        rate = st.number_input("Rate per Night", min_value=50)
        capacity = st.number_input("Capacity", min_value=1)
        submitted = st.form_submit_button("Add/Update Apartment")
        if submitted:
            st.session_state.apartments[name] = {"rate": rate, "capacity": capacity}
            st.success(f"Apartment {name} added/updated!")

# -----------------------------
# Supplementary Items Page
# -----------------------------
def items_page():
    st.title("🛎️ Manage Supplementary Items")

    if st.session_state.supplementary_items:
        st.subheader("Available Items")
        item_data = [
            {"Item": name, "Price ($)": details["price"]}
            for name, details in st.session_state.supplementary_items.items()
        ]
        st.table(item_data)
    else:
        st.info("No items added yet.")

    with st.form("add_item"):
        name = st.text_input("Item Name")
        price = st.number_input("Price", min_value=1)
        submitted = st.form_submit_button("Add/Update Item")
        if submitted:
            st.session_state.supplementary_items[name] = {"price": price}
            st.success(f"Item {name} added/updated!")

# -----------------------------
# Guests Page
# -----------------------------
def guests_page():
    st.title("👤 Guest Profiles")

    if st.session_state.guests:
        guest_data = [
            {"Guest": name, "Reward Points": details["points"]}
            for name, details in st.session_state.guests.items()
        ]
        st.table(guest_data)
    else:
        st.info("No guests registered yet.")

# -----------------------------
# History Page
# -----------------------------
def history_page():
    st.title("📜 Booking History")
    guest_name = st.text_input("Enter Guest Name to Search")
    if guest_name and guest_name in st.session_state.booking_history:
        history = st.session_state.booking_history[guest_name]
        st.subheader(f"Booking History for {guest_name}")
        history_data = []
        for idx, record in enumerate(history, start=1):
            items_str = ", ".join([f"{item} (x{qty})" for item, qty in record["items"]])
            history_data.append({
                "Booking #": idx,
                "Items": items_str,
                "Total Cost ($)": record["total_cost"],
                "Rewards Earned": record["earned_rewards"]
            })
        st.table(history_data)
    elif guest_name:
        st.warning("Guest not found.")

# -----------------------------
# Sidebar Navigation
# -----------------------------
pages = {
    "📊 Dashboard": dashboard_page,
    "📝 Book a Stay": booking_page,
    "🏨 Apartments": apartments_page,
    "🛎️ Supplementary Items": items_page,
    "👤 Guests": guests_page,
    "📜 Booking History": history_page,
}

st.sidebar.title("Navigation")
choice = st.sidebar.radio("Go to", list(pages.keys()))
pages[choice]()
