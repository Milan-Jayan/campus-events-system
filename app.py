import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
import datetime

# ==========================================
# CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Campus Event Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a beautiful, sleek dark-mode UI
st.markdown("""
    <style>
    .main-header {
        font-family: 'Inter', sans-serif;
        color: #F8F9FA;
        text-align: center;
        padding-bottom: 2rem;
        font-weight: 800;
    }
    .event-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 25px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
        transition: transform 0.3s ease, background 0.3s ease;
    }
    .event-card:hover {
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 0.08);
    }
    .card-title {
        color: #00F2FE;
        margin-bottom: 15px;
    }
    .stButton>button {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        color: #1E1E1E;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(0, 242, 254, 0.4);
    }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE CONNECTION
# ==========================================
# IMPORTANT: Update these credentials to match your MySQL setup
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'campus_events_db'
}

@st.cache_resource
def get_db_connection():
    """Establish and return a MySQL connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error:
        # Silently fail here to allow mock data to show when DB is not configured
        return None

# Helper to run read queries (returns DataFrame)
def run_query(query, params=None):
    conn = get_db_connection()
    if conn and conn.is_connected():
        try:
            return pd.read_sql(query, conn, params=params)
        except Exception as e:
            st.error(f"Query Error: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

# Helper to run write queries (INSERT/UPDATE/DELETE)
def execute_query(query, params=None):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            return True, "Success"
        except Error as e:
            conn.rollback()
            return False, str(e)
        finally:
            cursor.close()
    return False, "Database connection failed"


# ==========================================
# DATA FETCHING WRAPPERS
# (Replace mock data with real queries once DB is connected)
# ==========================================
def fetch_upcoming_events():
    conn = get_db_connection()
    if conn and conn.is_connected():
        query = """
        SELECT e.event_id, e.event_name, c.club_name, e.event_date, v.venue_name, v.capacity, 
               (SELECT COUNT(*) FROM Tickets t WHERE t.event_id = e.event_id) as tickets_sold
        FROM Events e
        JOIN Clubs c ON e.club_id = c.club_id
        JOIN Venues v ON e.venue_id = v.venue_id
        """
        df = run_query(query)
        if not df.empty: return df
    
    # --- MOCK DATA FOR UI PREVIEW ---
    return pd.DataFrame({
        "event_id": [1, 2, 3],
        "event_name": ["Tech Hackathon", "Spring Concert", "Debate Championship"],
        "club_name": ["Computer Science Club", "Music Society", "Debate Club"],
        "event_date": ["2026-06-15", "2026-06-20", "2026-07-01"],
        "venue_name": ["Main Auditorium", "Open Air Theatre", "Lecture Hall A"],
        "capacity": [500, 1000, 200],
        "tickets_sold": [450, 1000, 150]
    })

def fetch_students():
    conn = get_db_connection()
    if conn and conn.is_connected():
        # Adjust table/column names based on your actual schema
        return run_query("SELECT student_id, CONCAT(first_name, ' ', last_name, ' (', student_id, ')') AS display_name FROM Students")
    
    # --- MOCK DATA ---
    return pd.DataFrame({
        "student_id": ["25MCAR0285", "24BCS012", "23BBA111"],
        "display_name": ["Milan Jayan (25MCAR0285)", "Alice Smith (24BCS012)", "Bob Jones (23BBA111)"]
    })

def fetch_leaderboard():
    conn = get_db_connection()
    if conn and conn.is_connected():
        query = """
        SELECT c.club_name, COUNT(t.ticket_id) as tickets_sold
        FROM Clubs c
        LEFT JOIN Events e ON c.club_id = e.club_id
        LEFT JOIN Tickets t ON e.event_id = t.event_id
        GROUP BY c.club_id
        ORDER BY tickets_sold DESC
        """
        df = run_query(query)
        if not df.empty: return df

    # --- MOCK DATA ---
    return pd.DataFrame({
        "club_name": ["Computer Science Club", "Music Society", "Debate Club", "Art Society", "Sports Team"],
        "tickets_sold": [1250, 980, 450, 320, 890]
    }).sort_values(by="tickets_sold", ascending=False).reset_index(drop=True)


# ==========================================
# UI COMPONENTS
# ==========================================
def show_dashboard():
    st.markdown("<h1 class='main-header'>🎉 Upcoming Events Dashboard</h1>", unsafe_allow_html=True)
    events_df = fetch_upcoming_events()
    
    if events_df.empty:
        st.info("No upcoming events found.")
        return
        
    cols = st.columns(3)
    for index, row in events_df.iterrows():
        col = cols[index % 3]
        with col:
            sold_out = row['tickets_sold'] >= row['capacity']
            status_color = "#FF4B4B" if sold_out else "#00F2FE"
            status_text = "SOLD OUT" if sold_out else "AVAILABLE"
            
            st.markdown(f"""
                <div class="event-card">
                    <h3 class="card-title">{row['event_name']}</h3>
                    <p><b>🏢 Club:</b> {row['club_name']}</p>
                    <p><b>📅 Date:</b> {row['event_date']}</p>
                    <p><b>📍 Venue:</b> {row['venue_name']}</p>
                    <hr style="opacity: 0.2">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span>Status: <strong style="color: {status_color};">{status_text}</strong></span>
                        <small>{row['tickets_sold']} / {row['capacity']} Booked</small>
                    </div>
                    <div style="width: 100%; background-color: rgba(255,255,255,0.1); border-radius: 5px; margin-top: 10px;">
                        <div style="width: {min((row['tickets_sold']/row['capacity'])*100, 100)}%; height: 8px; background-color: {status_color}; border-radius: 5px;"></div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

def show_registration():
    st.markdown("<h1 class='main-header'>📝 Student Registration</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='event-card'>", unsafe_allow_html=True)
        st.subheader("Join the Campus Network")
        
        with st.form("registration_form", clear_on_submit=True):
            student_id = st.text_input("Student ID (e.g., 25MCAR0285)")
            row1_col1, row1_col2 = st.columns(2)
            first_name = row1_col1.text_input("First Name")
            last_name = row1_col2.text_input("Last Name")
            email = st.text_input("University Email")
            
            submitted = st.form_submit_button("Register Student", use_container_width=True)
            
            if submitted:
                if student_id and first_name:
                    conn = get_db_connection()
                    if conn and conn.is_connected():
                        query = "INSERT INTO Students (student_id, first_name, last_name, email) VALUES (%s, %s, %s, %s)"
                        success, msg = execute_query(query, (student_id, first_name, last_name, email))
                    else:
                        success, msg = True, "Mock Success! (Connect DB to save real data)"
                    
                    if success:
                        st.success(f"✅ Successfully registered {first_name} {last_name} ({student_id})!")
                        st.balloons()
                    else:
                        st.error(f"Registration failed: {msg}")
                else:
                    st.warning("Please fill in Student ID and First Name.")
        st.markdown("</div>", unsafe_allow_html=True)

def show_booking():
    st.markdown("<h1 class='main-header'>🎟️ Ticket Booking Portal</h1>", unsafe_allow_html=True)
    
    events_df = fetch_upcoming_events()
    students_df = fetch_students()
    
    # Filter only available events
    available_events = events_df[events_df['tickets_sold'] < events_df['capacity']]
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='event-card'>", unsafe_allow_html=True)
        st.subheader("Secure Your Spot")
        
        # Create mapping dictionaries for dropdowns
        student_options = {"-- Select Profile --": None}
        for _, row in students_df.iterrows():
            student_options[row['display_name']] = row['student_id']
            
        event_options = {"-- Select Event --": None}
        for _, row in available_events.iterrows():
            event_options[f"{row['event_name']} ({row['event_date']})"] = row['event_id']
        
        selected_student_name = st.selectbox("Select Student Profile", list(student_options.keys()))
        selected_event_name = st.selectbox("Select Event", list(event_options.keys()))
        
        if st.button("Book Ticket", use_container_width=True):
            stud_id = student_options[selected_student_name]
            ev_id = event_options[selected_event_name]
            
            if stud_id and ev_id:
                conn = get_db_connection()
                if conn and conn.is_connected():
                    query = "INSERT INTO Tickets (student_id, event_id) VALUES (%s, %s)"
                    success, msg = execute_query(query, (stud_id, ev_id))
                else:
                    success, msg = True, "Mock Success! (Connect DB to save real data)"
                
                if success:
                    st.success(f"🎉 Ticket booked successfully for {selected_student_name}!")
                else:
                    st.error(f"Booking failed: {msg}")
            else:
                st.warning("Please select both a student profile and an event.")
        st.markdown("</div>", unsafe_allow_html=True)

def show_analytics():
    st.markdown("<h1 class='main-header'>📊 Analytics Leaderboard</h1>", unsafe_allow_html=True)
    
    leaderboard_data = fetch_leaderboard()
    
    if leaderboard_data.empty:
        st.info("No analytics data available.")
        return

    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("<div class='event-card'>", unsafe_allow_html=True)
        st.subheader("Club Engagement (Total Tickets Sold)")
        # Beautiful native Streamlit bar chart
        st.bar_chart(leaderboard_data.set_index("club_name"), color="#00F2FE")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='event-card'>", unsafe_allow_html=True)
        st.subheader("🏆 Top Clubs")
        for index, row in leaderboard_data.head(5).iterrows():
            if index == 0: medal = "🥇"
            elif index == 1: medal = "🥈"
            elif index == 2: medal = "🥉"
            else: medal = "🏅"
            
            st.markdown(f"""
                <div style="padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">
                    <span style="font-size: 1.5rem;">{medal}</span> 
                    <b style="font-size: 1.1rem;">{row['club_name']}</b><br>
                    <span style="color: #00F2FE; font-size: 1rem; margin-left: 35px;">{row['tickets_sold']} tickets sold</span>
                </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# MAIN ROUTING
# ==========================================
def main():
    st.sidebar.markdown("<h2 style='text-align: center;'>🎓 Campus Hub</h2>", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    menu_selection = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Registration", "Booking Portal", "Analytics"]
    )
    
    st.sidebar.markdown("---")
    
    # DB Status Indicator
    conn = get_db_connection()
    if conn and conn.is_connected():
        st.sidebar.success("🟢 DB Connected")
    else:
        st.sidebar.warning("🟡 Using Mock Data (DB Disconnected)")
        st.sidebar.caption("Update `DB_CONFIG` in code to connect MySQL.")
    
    st.sidebar.markdown("<br><br><br><br>", unsafe_allow_html=True)
    st.sidebar.caption("© 2026 Campus Event Management System")

    # Route to the selected page
    if menu_selection == "Dashboard":
        show_dashboard()
    elif menu_selection == "Registration":
        show_registration()
    elif menu_selection == "Booking Portal":
        show_booking()
    elif menu_selection == "Analytics":
        show_analytics()

if __name__ == "__main__":
    main()
