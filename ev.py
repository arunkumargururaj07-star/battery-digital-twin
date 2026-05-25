import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import time
import random
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION & STYLING
# ==========================================
st.set_page_config(
    page_title="AI Smart EV Assistant",
    page_icon="🛵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better look
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .alert-box {
        padding: 15px;
        border-radius: 10px;
        color: white;
        font-weight: bold;
        text-align: center;
        animation: pulse 2s infinite;
    }
    .red { background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%); }
    .green { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
    .orange { background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%); }
    .blue { background: linear-gradient(135deg, #2193b0 0%, #6dd5ed 100%); }
    .info-box {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.8; }
        100% { opacity: 1; }
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# 2. AI MODEL INITIALIZATION
# ==========================================
@st.cache_resource
def train_ai_model():
    """
    Trains a Linear Regression model on dummy data.
    Logic: Range depends on Battery % (positive) and Speed (negative).
    """
    # Generating dummy training data
    X = np.array([
        [100, 20], [100, 40], [100, 60],
        [80, 20], [80, 40], [80, 60],
        [60, 20], [60, 40], [60, 60],
        [40, 20], [40, 40], [40, 60],
        [20, 20], [20, 40], [20, 60]
    ])
    # Target: Predicted Range (km)
    y = np.array([50, 45, 35, 40, 35, 28, 30, 25, 20, 20, 15, 12, 10, 8, 5])

    model = LinearRegression()
    model.fit(X, y)
    return model


ai_model = train_ai_model()

# ==========================================
# 3. SESSION STATE (Memory for Simulation)
# ==========================================
if 'battery' not in st.session_state:
    st.session_state.battery = 100.0
if 'speed' not in st.session_state:
    st.session_state.speed = 30.0
if 'distance' not in st.session_state:
    st.session_state.distance = 0.0
if 'energy_consumed' not in st.session_state:
    st.session_state.energy_consumed = 0.0
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['Time', 'Battery', 'Speed', 'Range', 'Efficiency'])
if 'simulating' not in st.session_state:
    st.session_state.simulating = False
if 'trip_start_time' not in st.session_state:
    st.session_state.trip_start_time = datetime.now()
if 'maintenance_alerts' not in st.session_state:
    st.session_state.maintenance_alerts = []


# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================
def predict_range(battery, speed):
    """Uses AI model to predict range"""
    if battery <= 0:
        return 0
    input_data = np.array([[battery, speed]])
    prediction = ai_model.predict(input_data)[0]
    return max(0, round(prediction, 2))


def classify_rider(speed, efficiency):
    """Classifies rider behavior"""
    if speed > 50 or efficiency < 40:
        return "Aggressive ⚠️"
    elif speed < 30 and efficiency > 80:
        return "Efficient ✅"
    else:
        return "Normal 😐"


def generate_alerts(battery, speed, rider_type):
    """Generates smart alerts"""
    alerts = []
    if battery < 20:
        alerts.append(("🔴 CRITICAL: Low Battery! Charge Immediately!", "red"))
    elif battery < 40:
        alerts.append(("🟠 WARNING: Battery Low! Find Charging Station.", "orange"))

    if speed > 55:
        alerts.append(("⚠️ DANGER: High Speed! Risk of Accident & Challan.", "orange"))
    elif speed > 40:
        alerts.append(("⚡ Caution: Speed Above Limit.", "orange"))

    if rider_type == "Efficient ✅":
        alerts.append(("🟢 Excellent! Eco-Friendly Riding.", "green"))
    elif rider_type == "Aggressive ⚠️":
        alerts.append(("🔴 Warning: Aggressive Riding Detected!", "red"))

    if not alerts:
        alerts.append(("🔵 System Normal - All Good!", "blue"))

    return alerts


def simulate_step():
    """Runs one minute of simulation"""
    if st.session_state.battery <= 0:
        return False

    # Randomize speed slightly to simulate real road
    current_speed = st.session_state.speed
    new_speed = max(0, min(80, current_speed + random.randint(-5, 5)))

    # Calculate battery drain (Higher speed = more drain)
    drain = (new_speed * 0.05) + 0.2
    new_battery = max(0, st.session_state.battery - drain)

    # Update Distance
    new_distance = st.session_state.distance + (new_speed / 60)  # km per minute

    # Update Energy Consumed
    energy_used = drain * 0.5  # kWh
    new_energy = st.session_state.energy_consumed + energy_used

    # Update State
    st.session_state.speed = round(new_speed, 1)
    st.session_state.battery = round(new_battery, 1)
    st.session_state.distance = round(new_distance, 2)
    st.session_state.energy_consumed = round(new_energy, 2)

    # Calculate Efficiency
    efficiency = max(0, min(100, 100 - (new_speed * 1.2)))

    # Record History for Graph
    predicted_r = predict_range(st.session_state.battery, st.session_state.speed)
    new_row = {
        'Time': len(st.session_state.history),
        'Battery': st.session_state.battery,
        'Speed': st.session_state.speed,
        'Range': predicted_r,
        'Efficiency': efficiency
    }
    st.session_state.history = pd.concat([st.session_state.history, pd.DataFrame([new_row])], ignore_index=True)

    # Update Maintenance Alerts
    update_maintenance_alerts(st.session_state.battery, st.session_state.distance)

    return True


def update_maintenance_alerts(battery, distance):
    """Updates maintenance alerts based on usage"""
    alerts = []

    if battery < 20:
        alerts.append("🔋 Battery Health: Low - Consider Charging")
    elif battery < 50:
        alerts.append("🔋 Battery Health: Moderate")
    else:
        alerts.append("🔋 Battery Health: Good ✅")

    if distance > 10:
        alerts.append("🔧 Service Due Soon (500 km)")
    else:
        alerts.append("🔧 Service Status: OK ✅")

    if random.random() < 0.1:  # 10% chance
        alerts.append("⚠️ Tire Pressure: Check Recommended")
    else:
        alerts.append("🛞 Tire Pressure: Normal ✅")

    st.session_state.maintenance_alerts = alerts


def calculate_trip_summary():
    """Calculate trip statistics"""
    elapsed = datetime.now() - st.session_state.trip_start_time
    minutes = elapsed.total_seconds() / 60

    avg_speed = st.session_state.distance / (minutes / 60) if minutes > 0 else 0
    cost = st.session_state.distance * 0.15  # ₹0.15 per km (electricity)
    petrol_cost = st.session_state.distance * 2.50  # ₹2.50 per km (petrol equivalent)
    savings = petrol_cost - cost
    co2_saved = st.session_state.distance * 0.12  # kg CO2

    return {
        'duration': f"{int(minutes)} min",
        'distance': f"{st.session_state.distance:.2f} km",
        'avg_speed': f"{avg_speed:.1f} km/h",
        'cost': f"₹{cost:.2f}",
        'petrol_cost': f"₹{petrol_cost:.2f}",
        'savings': f"₹{savings:.2f}",
        'co2_saved': f"{co2_saved:.2f} kg",
        'energy': f"{st.session_state.energy_consumed:.2f} kWh"
    }


def get_charging_stations():
    """Returns dummy charging station data"""
    stations = [
        {'Name': 'ChargePoint Central', 'Distance': '2.5 km', 'Available': '3/5', 'Time': '45 min'},
        {'Name': 'Green Energy Hub', 'Distance': '4.1 km', 'Available': '5/5', 'Time': '30 min'},
        {'Name': 'EV Fast Charge', 'Distance': '6.8 km', 'Available': '1/3', 'Time': '60 min'},
        {'Name': 'Eco Station', 'Distance': '8.2 km', 'Available': '4/4', 'Time': '40 min'}
    ]
    return pd.DataFrame(stations)


# ==========================================
# 5. DASHBOARD UI
# ==========================================

# Header with Logo and Time
col_logo, col_title, col_time = st.columns([1, 6, 2])
with col_logo:
    st.markdown("# 🛵")
with col_title:
    st.title("AI-Based Smart EV Assistant Dashboard")
with col_time:
    st.markdown(f"### 🕐 {datetime.now().strftime('%H:%M:%S')}")

st.markdown("### Real-time Monitoring • AI Range Prediction • Safety Alerts • Eco Tracking")
st.markdown("---")

# Sidebar Controls
st.sidebar.header("⚙️ Control Panel")
st.sidebar.markdown("---")

reset_btn = st.sidebar.button("🔄 Reset Simulation", use_container_width=True)
start_btn = st.sidebar.button("▶️ Simulate 1 Minute", use_container_width=True)
auto_btn = st.sidebar.checkbox("🔄 Auto-Simulate (Live)")

st.sidebar.markdown("---")
st.sidebar.subheader("📊 Quick Stats")
st.sidebar.metric("Total Trips", "1")
st.sidebar.metric("Total Distance", f"{st.session_state.distance:.1f} km")

if reset_btn:
    st.session_state.battery = 100.0
    st.session_state.speed = 30.0
    st.session_state.distance = 0.0
    st.session_state.energy_consumed = 0.0
    st.session_state.history = pd.DataFrame(columns=['Time', 'Battery', 'Speed', 'Range', 'Efficiency'])
    st.session_state.trip_start_time = datetime.now()
    st.session_state.maintenance_alerts = []
    st.rerun()

# Auto Simulation Logic
if auto_btn:
    simulate_step()
    st.rerun()

# Manual Simulation
if start_btn:
    simulate_step()

# --- MAIN METRICS ---
st.subheader("📈 Live Vehicle Metrics")
col1, col2, col3, col4 = st.columns(4)

current_range = predict_range(st.session_state.battery, st.session_state.speed)
efficiency_score = max(0, min(100, 100 - (st.session_state.speed * 1.2)))
rider_type = classify_rider(st.session_state.speed, efficiency_score)

with col1:
    battery_color = "🟢" if st.session_state.battery > 50 else "🟡" if st.session_state.battery > 20 else "🔴"
    st.metric(label=f"{battery_color} Battery Level", value=f"{st.session_state.battery:.1f}%",
              delta=f"{-0.5 if st.session_state.battery < 100 else 0}%" if st.session_state.history is not None else None)

with col2:
    st.metric(label="📏 AI Predicted Range", value=f"{current_range} km",
              delta=f"{-1.2} km" if len(st.session_state.history) > 0 else None)

with col3:
    eff_color = "🟢" if efficiency_score > 70 else "🟡" if efficiency_score > 40 else "🔴"
    st.metric(label=f"{eff_color} Efficiency Score", value=f"{efficiency_score:.1f}%",
              delta=f"{+2.5}%" if rider_type == "Efficient ✅" else f"{-1.5}%")

with col4:
    st.metric(label="👤 Rider Behavior", value=rider_type,
              delta="Good" if rider_type == "Efficient ✅" else "Caution")

# --- TRIP SUMMARY ---
st.markdown("---")
st.subheader("📊 Trip Summary")
summary = calculate_trip_summary()
col_s1, col_s2, col_s3, col_s4, col_s5, col_s6 = st.columns(6)

col_s1.markdown(f"""
    <div class="info-box">
        <h4>⏱️ Duration</h4>
        <h2>{summary['duration']}</h2>
    </div>
""", unsafe_allow_html=True)

col_s2.markdown(f"""
    <div class="info-box">
        <h4>📍 Distance</h4>
        <h2>{summary['distance']}</h2>
    </div>
""", unsafe_allow_html=True)

col_s3.markdown(f"""
    <div class="info-box">
        <h4>🎯 Avg Speed</h4>
        <h2>{summary['avg_speed']}</h2>
    </div>
""", unsafe_allow_html=True)

col_s4.markdown(f"""
    <div class="info-box">
        <h4>💰 Trip Cost</h4>
        <h2>{summary['cost']}</h2>
        <small>Petrol: {summary['petrol_cost']}</small>
    </div>
""", unsafe_allow_html=True)

col_s5.markdown(f"""
    <div class="info-box">
        <h4>💵 Savings</h4>
        <h2 style='color: #00cc00;'>{summary['savings']}</h2>
        <small>vs Petrol</small>
    </div>
""", unsafe_allow_html=True)

col_s6.markdown(f"""
    <div class="info-box">
        <h4>🌱 CO₂ Saved</h4>
        <h2 style='color: #00cc00;'>{summary['co2_saved']}</h2>
        <small>kg CO2</small>
    </div>
""", unsafe_allow_html=True)

# --- ALERTS SECTION ---
st.markdown("---")
st.subheader("🔔 Smart Alerts")
alerts = generate_alerts(st.session_state.battery, st.session_state.speed, rider_type)
alert_cols = st.columns(min(len(alerts), 3))
for i, alert in enumerate(alerts):
    with alert_cols[i % 3]:
        st.markdown(f'<div class="alert-box {alert[1]}">{alert[0]}</div>', unsafe_allow_html=True)

# --- MAINTENANCE ALERTS ---
st.markdown("---")
st.subheader("🔧 Maintenance Status")
maint_cols = st.columns(3)
for i, alert in enumerate(st.session_state.maintenance_alerts):
    with maint_cols[i % 3]:
        st.info(alert)

# --- GRAPHS & CHALLAN SECTION (Tabs) ---
tab1, tab2, tab3 = st.tabs(["📊 Live Analytics", "👮 Challan & Risk Info", "🔌 Charging Stations"])

with tab1:
    col_g1, col_g2 = st.columns(2)

    # Battery Graph
    with col_g1:
        if not st.session_state.history.empty:
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.plot(st.session_state.history['Time'], st.session_state.history['Battery'],
                    color='#00cc00', marker='o', linewidth=2, markersize=6, label='Battery %')
            ax.fill_between(st.session_state.history['Time'],
                            st.session_state.history['Battery'],
                            alpha=0.3, color='#00cc00')
            ax.set_title("🔋 Battery Drain Over Time", fontsize=14, fontweight='bold')
            ax.set_xlabel("Time (min)", fontsize=12)
            ax.set_ylabel("Battery %", fontsize=12)
            ax.grid(True, alpha=0.3)
            ax.legend()
            st.pyplot(fig)
        else:
            st.info(" Start simulation to see graphs.")

    # Speed & Efficiency Graph
    with col_g2:
        if not st.session_state.history.empty:
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.plot(st.session_state.history['Time'], st.session_state.history['Speed'],
                    color='#2193b0', marker='x', linewidth=2, markersize=6, label='Speed (km/h)')
            ax.plot(st.session_state.history['Time'], st.session_state.history['Efficiency'],
                    color='#f7971e', marker='s', linewidth=2, markersize=6, label='Efficiency %')
            ax.set_title("⚡ Speed vs Efficiency", fontsize=14, fontweight='bold')
            ax.set_xlabel("Time (min)", fontsize=12)
            ax.set_ylabel("Value", fontsize=12)
            ax.grid(True, alpha=0.3)
            ax.legend()
            st.pyplot(fig)
        else:
            st.info("👈 Start simulation to see graphs.")

    # Export Data Button
    if not st.session_state.history.empty:
        st.markdown("---")
        csv = st.session_state.history.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Trip Data (CSV)",
            data=csv,
            file_name=f"ev_trip_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

with tab2:
    st.subheader("👮‍♂️ Traffic Challan Section")

    # Vehicle Info
    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.markdown("""
        ### 📋 Vehicle Details
        - **Registration:** EV-2024-X99
        - **Owner:** Student Project
        - **Type:** Electric Scooty
        - **Battery:** 48V Lithium-ion
        """)

    with col_v2:
        st.markdown("""
        ### 📍 Current Location
        - **City:** Simulated City
        - **Zone:** Green Zone
        - **Speed Limit:** 40 km/h
        - **Status:** Active
        """)

    st.markdown("---")

    # Risk Assessment
    st.subheader("⚠️ Risk Assessment")
    if st.session_state.speed > 40:
        st.error(f"""
        ### 🚨 HIGH RISK DETECTED!
        - **Current Speed:** {st.session_state.speed} km/h
        - **Speed Limit:** 40 km/h
        - **Violation:** Overspeeding by {st.session_state.speed - 40} km/h
        - **Probable Fine:** ₹1000 - ₹2000
        - **Recommendation:** Reduce Speed Immediately!
        """)
    else:
        st.success("""
        ### ✅ SAFE RIDING
        - **Current Speed:** Within Limit
        - **Risk Level:** LOW
        - **Challan Probability:** Minimal
        - **Keep it up!**
        """)

    st.markdown("---")
    st.subheader("📜 Past Challan History")
    dummy_challan_df = pd.DataFrame({
        'Date': ['2024-01-15', '2024-02-20', '2024-03-10'],
        'Reason': ['No Helmet', 'Overspeeding', 'No Insurance'],
        'Amount': ['₹500', '₹1000', '₹2000'],
        'Status': ['Paid ✅', 'Paid ✅', 'Pending ⏳']
    })
    st.table(dummy_challan_df)

with tab3:
    st.subheader("🔌 Nearby Charging Stations")

    # Current battery status
    st.markdown(f"""
    ### 🔋 Current Battery: {st.session_state.battery:.1f}%
    ### 📏 Predicted Range: {current_range} km
    """)

    if st.session_state.battery < 30:
        st.warning("⚠️ Battery Low! Consider charging soon.")

    # Charging stations table
    stations_df = get_charging_stations()
    st.dataframe(stations_df, use_container_width=True)

    # Charging time estimator
    st.markdown("---")
    st.subheader("⏱️ Charging Time Estimator")
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.info("""
        **Fast Charger (DC)**
        - 0-80%: 45 minutes
        - 80-100%: 30 minutes
        """)
    with col_c2:
        st.info("""
        **Normal Charger (AC)**
        - 0-80%: 3 hours
        - 80-100%: 1 hour
        """)

    # Nearest station recommendation
    if st.session_state.battery < 20:
        st.error("🚨 URGENT: Nearest charging station is 2.5 km away!")
    elif st.session_state.battery < 40:
        st.warning("⚠️ Recommended: Charge at Green Energy Hub (4.1 km)")
    else:
        st.success("✅ No charging needed at this time")

# ==========================================
# 6. FOOTER
# ==========================================
st.markdown("---")
col_f1, col_f2, col_f3 = st.columns(3)
with col_f1:
    st.markdown("**👨‍💻 Developed By:** [Your Name]")
with col_f2:
    st.markdown("**🎓 Guide:** [Professor Name]")
with col_f3:
    st.markdown("**🏫 Institution:** [College Name]")

st.markdown("""
<center>
<small>Powered by Python • Streamlit • Scikit-Learn • AI/ML</small>
</center>
""", unsafe_allow_html=True)

# Auto-refresh time display
time.sleep(1)