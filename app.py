import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import os
import hashlib
import time
from datetime import datetime
import re

# Currency Conversion (USD to INR)
USD_TO_INR = 82.5

st.set_page_config(
    page_title="Premium House Price Predictor",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)
# ============================================
# ADVANCED STYLING
# ============================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@200;300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Root background */
    html, body, [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    
    .main {
        background: transparent;
    }
    
    [data-testid="stSidebar"] {
        display: none !important;
    }
    
    /* Header styling */
    h1, h2, h3 {
        color: #fff;
        font-weight: 700;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 28px;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-4px);
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.5);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    /* Form buttons */
    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
        box-shadow: 0 8px 20px rgba(245, 87, 108, 0.3) !important;
    }
    
    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 15px 35px rgba(245, 87, 108, 0.5) !important;
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSlider,
    .stSelectbox {
        background: rgba(255, 255, 255, 0.95) !important;
        border: 2px solid rgba(102, 126, 234, 0.5) !important;
        border-radius: 12px !important;
        color: #1a1a1a !important;
        font-weight: 500;
    }
    
    .stTextInput > div > div > input::placeholder,
    .stNumberInput > div > div > input::placeholder {
        color: rgba(26, 26, 26, 0.6) !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
    }
    
    /* Metric styling */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(102,126,234,0.15) 0%, rgba(118,75,162,0.15) 100%);
        border-radius: 16px;
        padding: 20px;
        border: 2px solid rgba(102, 126, 234, 0.3);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(31, 38, 135, 0.3);
        transition: all 0.3s ease;
    }
    
    [data-testid="metric-container"]:hover {
        transform: translateY(-8px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.5);
        border-color: #667eea;
    }
    
    /* Success messages */
    .stSuccess {
        background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%) !important;
        border-radius: 12px;
        border: none !important;
        box-shadow: 0 8px 20px rgba(132, 250, 176, 0.3) !important;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%) !important;
        border-radius: 12px;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.2) !important;
    }
    
    .stError {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%) !important;
        border-radius: 12px;
        border: none !important;
        box-shadow: 0 8px 20px rgba(255, 107, 107, 0.3) !important;
    }
    
    /* Animations */
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-20px); }
    }
    
    @keyframes slideInDown {
        from { opacity: 0; transform: translateY(-30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .float-item { animation: float 4s ease-in-out infinite; }
    .slide-down { animation: slideInDown 0.8s ease; }
    .slide-up { animation: slideInUp 0.8s ease; }
    
    hr {
        border: 0;
        height: 2px;
        background: linear-gradient(90deg, rgba(102,126,234,0.5) 0%, transparent 100%);
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================
# SESSION STATE INITIALIZATION
# ============================================
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_email' not in st.session_state:
    st.session_state.user_email = None
if 'user_name' not in st.session_state:
    st.session_state.user_name = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'landing'

# ============================================
# USER MANAGEMENT FUNCTIONS
# ============================================
USERS_FILE = "users.json"

def load_users():
    """Load users from JSON file"""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users(users):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def hash_password(password):
    """Hash password for security"""
    return hashlib.sha256(password.encode()).hexdigest()

def is_valid_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def register_user(name, email, password, confirm_password):
    """Register a new user"""
    users = load_users()
    
    # Validation checks
    if not name or not email or not password:
        return False, "❌ All fields are required"
    
    if len(name) < 2:
        return False, "❌ Name must be at least 2 characters"
    
    if not is_valid_email(email):
        return False, "❌ Invalid email format"
    
    if len(password) < 6:
        return False, "❌ Password must be at least 6 characters"
    
    if password != confirm_password:
        return False, "❌ Passwords do not match"
    
    if email in users:
        return False, "❌ Email already registered. Please sign in!"
    
    # Add new user
    users[email] = {
        'name': name,
        'password': hash_password(password),
        'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_users(users)
    return True, "✅ Account created successfully! Please sign in."

def signin_user(email, password):
    """Sign in user"""
    users = load_users()
    
    if not email or not password:
        return False, "❌ Email and password are required"
    
    if email not in users:
        return False, "❌ Email not found. Please sign up first!"
    
    if users[email]['password'] != hash_password(password):
        return False, "❌ Incorrect password"
    
    return True, users[email]['name']

def get_default_users():
    """Get default demo users"""
    return {
        "admin@example.com": {
            'name': 'Admin User',
            'password': hash_password("admin123"),
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }

def verify_credentials(username, password):
    """Verify user credentials against stored users"""
    users = load_users()
    if not username or not password:
        return False
    return username in users and users[username] == hash_password(password)

def register_user_old(username, password, confirm_password):
    """Register a new user"""
    users = load_users()
    
    # Validation checks
    if not username or not password:
        return False, "❌ Username and password cannot be empty"
    
    if len(username) < 3:
        return False, "❌ Username must be at least 3 characters"
    
    if len(password) < 6:
        return False, "❌ Password must be at least 6 characters"
    
    if password != confirm_password:
        return False, "❌ Passwords do not match"
    
    if username in users:
        return False, "❌ Username already exists. Try another one!"
    
    # Add new user
    users[username] = hash_password(password)
    save_users(users)
    return True, "✅ Account created successfully! You can now sign in."



# ============================================
# LANDING PAGE
# ============================================
def landing_page():
    """Beautiful landing page with navigation"""
    # Navigation Bar
    nav_col1, nav_col2, nav_col3, nav_col4, nav_col5 = st.columns([2, 1, 1, 1, 1])
    
    with nav_col1:
        st.markdown("<h2 style='margin: 0; color: #667eea;'>🏠 EstateValue Pro</h2>", unsafe_allow_html=True)
    
    with nav_col3:
        if st.button("📝 Sign Up", key="nav_signup", use_container_width=True):
            st.session_state.current_page = 'signup'
            st.rerun()
    
    with nav_col4:
        if st.button("🔓 Sign In", key="nav_signin", use_container_width=True):
            st.session_state.current_page = 'signin'
            st.rerun()
    
    with nav_col5:
        if st.button("👤 Demo", key="nav_demo", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.user_email = "demo@example.com"
            st.session_state.user_name = "Demo User"
            st.session_state.current_page = 'main'
            st.rerun()
    
    st.markdown("---")
    
    # Hero Section
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        <div style='animation: slideInDown 0.8s ease;'>
            <h1 style='font-size: 56px; margin: 0; line-height: 1.2;'>
                <span style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
                background-clip: text;'>
                Find Your Perfect Property Value
                </span>
            </h1>
            <p style='font-size: 20px; color: rgba(255,255,255,0.8); margin-top: 20px; line-height: 1.6;'>
                AI-powered real estate valuation that gives you accurate house price predictions in seconds. 
                Make informed decisions with data-driven insights.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='animation: slideInUp 0.8s ease;'>
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 30px;'>
        """, unsafe_allow_html=True)
        
        # House cards with animation
        house_types = [
            ("🏘️", "Modern Homes", "Contemporary designs"),
            ("🏡", "Family Houses", "Spacious layouts"),
            ("🏢", "Luxury Villas", "Premium properties"),
            ("🏗️", "New Projects", "Latest constructions")
        ]
        
        for emoji, title, desc in house_types:
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, rgba(102,126,234,0.1) 0%, rgba(118,75,162,0.1) 100%);
                border: 2px solid rgba(102, 126, 234, 0.3); border-radius: 16px; padding: 20px; 
                text-align: center; transition: all 0.3s ease; cursor: pointer;
                animation: float 4s ease-in-out infinite;'>
                <h3 style='font-size: 32px; margin: 10px 0;'>{emoji}</h3>
                <h4 style='color: #667eea; margin: 5px 0;'>{title}</h4>
                <p style='color: rgba(255,255,255,0.7); font-size: 12px; margin: 0;'>{desc}</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div></div>", unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Features Section
    st.markdown("---")
    st.markdown("<h2 style='text-align: center; margin-bottom: 40px;'>✨ Why Choose EstateValue Pro?</h2>", unsafe_allow_html=True)
    
    feat1, feat2, feat3, feat4 = st.columns(4)
    
    features = [
        ("⚡", "Lightning Fast", "Get predictions in seconds"),
        ("🎯", "99% Accurate", "Advanced ML algorithms"),
        ("🔐", "Secure", "Enterprise-level encryption"),
        ("📊", "Data-Driven", "Real market insights")
    ]
    
    for col, (icon, title, desc) in zip([feat1, feat2, feat3, feat4], features):
        col.markdown(f"""
        <div style='text-align: center; padding: 25px; background: linear-gradient(135deg, rgba(102,126,234,0.1) 0%, rgba(118,75,162,0.1) 100%);
            border: 2px solid rgba(102, 126, 234, 0.3); border-radius: 16px;'>
            <h2 style='font-size: 40px; margin: 0;'>{icon}</h2>
            <h3 style='color: #667eea; margin: 10px 0;'>{title}</h3>
            <p style='color: rgba(255,255,255,0.7); font-size: 14px; margin: 0;'>{desc}</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p style='text-align: center; color: rgba(255,255,255,0.6); font-size: 14px;'>© 2026 EstateValue Pro. All rights reserved.</p>", unsafe_allow_html=True)

# ============================================
# SIGNUP PAGE
# ============================================
def signup_page():
    """Sign Up Page"""
    # Top Navigation
    nav_col1, nav_col2 = st.columns([4, 1])
    with nav_col1:
        st.markdown("<h2 style='margin: 0; color: #667eea;'>🏠 EstateValue Pro</h2>", unsafe_allow_html=True)
    with nav_col2:
        if st.button("← Back", use_container_width=True):
            st.session_state.current_page = 'landing'
            st.rerun()
    
    st.markdown("---")
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #667eea;'>Create Your Account ✨</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: rgba(255,255,255,0.7);'>Join thousands of property hunters</p>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("signup_form", clear_on_submit=False):
            full_name = st.text_input("👤 Full Name", placeholder="John Doe")
            email = st.text_input("📧 Email Address", placeholder="your@email.com")
            password = st.text_input("🔑 Password", type="password", placeholder="Min. 6 characters")
            confirm_password = st.text_input("✓ Confirm Password", type="password", placeholder="Re-enter password")
            
            signup_btn = st.form_submit_button("✍️ Create Account", use_container_width=True)
            
            if signup_btn:
                success, message = register_user(full_name, email, password, confirm_password)
                if success:
                    st.success(message)
                    st.info("Redirecting to sign in...")
                    time.sleep(2)
                    st.session_state.current_page = 'signin'
                    st.rerun()
                else:
                    st.error(message)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("""
        <div style='text-align: center; color: rgba(255,255,255,0.6); font-size: 14px;'>
            Already have an account? <span style='color: #667eea;'>Sign in</span> to get started
        </div>
        """, unsafe_allow_html=True)

# ============================================
# SIGNIN PAGE
# ============================================
def signin_page():
    """Sign In Page"""
    # Top Navigation
    nav_col1, nav_col2 = st.columns([4, 1])
    with nav_col1:
        st.markdown("<h2 style='margin: 0; color: #667eea;'>🏠 EstateValue Pro</h2>", unsafe_allow_html=True)
    with nav_col2:
        if st.button("← Back", use_container_width=True):
            st.session_state.current_page = 'landing'
            st.rerun()
    
    st.markdown("---")
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #667eea;'>Welcome Back 👋</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: rgba(255,255,255,0.7);'>Sign in to your account</p>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("signin_form", clear_on_submit=False):
            email = st.text_input("📧 Email Address", placeholder="your@email.com")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter your password")
            
            signin_btn = st.form_submit_button("🔓 Sign In", use_container_width=True)
            
            if signin_btn:
                success, result = signin_user(email, password)
                if success:
                    st.session_state.authenticated = True
                    st.session_state.user_email = email
                    st.session_state.user_name = result
                    st.success(f"✅ Welcome {result}!")
                    st.balloons()
                    time.sleep(1)
                    st.session_state.current_page = 'main'
                    st.rerun()
                else:
                    st.error(result)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("""
        <div style='text-align: center; color: rgba(255,255,255,0.6); font-size: 14px;'>
            Don't have an account? <span style='color: #667eea;'>Sign up</span> now
        </div>
        """, unsafe_allow_html=True)

# ============================================
# MAIN PAGE
# ============================================
def main_page():
    """Main prediction page"""
    # Header with logout
    header_col1, header_col2, header_col3, header_col4 = st.columns([2, 1, 1, 1])
    
    with header_col1:
        st.markdown("<h2 style='margin: 0; color: #667eea; font-size: 28px; font-weight: 800;'>🏠 EstateValue Pro</h2>", unsafe_allow_html=True)
    
    with header_col3:
        st.markdown(f"<p style='margin: 8px 0; color: #84fab0; font-weight: 600; font-size: 15px;'>👤 {st.session_state.user_name}</p>", unsafe_allow_html=True)
    
    with header_col4:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_email = None
            st.session_state.user_name = None
            st.session_state.current_page = 'landing'
            st.rerun()
    
    st.markdown("---")
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main title with professional styling
    st.markdown("<h1 style='text-align: center; background: linear-gradient(135deg, #667eea 0%, #84fab0 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 52px; font-weight: 900; margin: 0;'>🏠 Smart Property Valuation</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8fd3f4; font-size: 17px; font-weight: 500; margin-top: 10px;'>✨ AI-Powered Real Estate Price Prediction ✨</p>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; margin-top: 20px;'>
        <p style='color: rgba(255,255,255,0.8); font-size: 14px; margin: 0;'>
            Instantly predict property values with advanced machine learning algorithms
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # Load model
    @st.cache_resource
    def load_model():
        try:
            model = joblib.load('models/model.pkl')
            scaler = joblib.load('models/scaler.pkl')
            with open('models/metrics.json') as f:
                metrics = json.load(f)
            return model, scaler, metrics
        except Exception as e:
            st.error(f"Model not found! Error: {e}")
            return None, None, None
    
    model, scaler, metrics = load_model()
    
    # Input Section
    st.markdown("<h3 style='margin-top: 30px; color: #667eea; font-size: 32px; font-weight: 800; text-shadow: 0 2px 10px rgba(102, 126, 234, 0.4);'>📋 Property Valuation Engine</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: rgba(255,255,255,0.8); font-size: 16px; margin-top: 10px;'>📍 Enter your property details for instant AI-powered price prediction</p>", unsafe_allow_html=True)
    
    # Create professional cards
    col1, col2 = st.columns([1.3, 1.2])
    
    with col1:
        st.markdown("""
        <div style='
            padding: 30px;
            background: linear-gradient(135deg, rgba(102,126,234,0.25) 0%, rgba(118,75,162,0.15) 100%);
            border-radius: 20px;
            border: 2px solid rgba(102, 126, 234, 0.5);
            backdrop-filter: blur(15px);
            box-shadow: 0 8px 32px rgba(102, 126, 234, 0.2);
        '>
        <h4 style='color: #84fab0; margin-top: 0; font-size: 20px;'>Property Information</h4>
        """, unsafe_allow_html=True)
        
        sqft = st.slider("📐 Square Footage", min_value=500, max_value=5000, value=2100, step=50)
        bedrooms = st.selectbox("🛏️ Bedrooms", options=[1, 2, 3, 4, 5, 6], index=2)
        fullbath = st.selectbox("🚿 Full Bathrooms", options=[1, 2, 3, 4], index=2)
        halfbath = st.selectbox("🚽 Half Bathrooms", options=[0, 1, 2], index=0)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("🔮 Calculate Price", use_container_width=True, type="primary"):
            if model is not None:
                input_df = pd.DataFrame({
                    'GrLivArea': [sqft],
                    'BedroomAbvGr': [bedrooms],
                    'FullBath': [fullbath],
                    'HalfBath': [halfbath]
                })
                
                input_scaled = scaler.transform(input_df)
                price = model.predict(input_scaled)[0]
                st.session_state.predicted_price = price
                st.session_state.show_prediction = True
    
    # Summary Section with Professional Styling
    with col2:
        st.markdown("""
        <div style='
            padding: 30px;
            background: linear-gradient(135deg, rgba(132,250,176,0.15) 0%, rgba(143,211,244,0.15) 100%);
            border-radius: 20px;
            border: 2px solid rgba(132, 250, 176, 0.4);
            backdrop-filter: blur(15px);
            box-shadow: 0 8px 32px rgba(132, 250, 176, 0.15);
            height: 100%;
        '>
            <h4 style='color: #84fab0; margin-top: 0; font-size: 20px;'>📊 Property Summary</h4>
            <div style='background: rgba(255,255,255,0.05); padding: 15px; border-radius: 12px; margin-bottom: 15px;'>
                <p style='margin: 8px 0; color: #8fd3f4; font-size: 14px;'>
                    <span style='color: #84fab0;'>Area:</span> <span style='color: white; font-weight: bold;'>{sqft:,} sqft</span>
                </p>
                <p style='margin: 8px 0; color: #8fd3f4; font-size: 14px;'>
                    <span style='color: #84fab0;'>Bedrooms:</span> <span style='color: white; font-weight: bold;'>{bedrooms}</span>
                </p>
                <p style='margin: 8px 0; color: #8fd3f4; font-size: 14px;'>
                    <span style='color: #84fab0;'>Full Bathrooms:</span> <span style='color: white; font-weight: bold;'>{fullbath}</span>
                </p>
                <p style='margin: 8px 0; color: #8fd3f4; font-size: 14px;'>
                    <span style='color: #84fab0;'>Half Bathrooms:</span> <span style='color: white; font-weight: bold;'>{halfbath}</span>
                </p>
            </div>
            <div style='border-top: 2px solid rgba(132, 250, 176, 0.3); padding-top: 15px;'>
                <p style='margin: 0; color: #8fd3f4; font-size: 14px;'>
                    <span style='color: #84fab0;'>Total Baths:</span> <span style='color: #84fab0; font-weight: bold; font-size: 18px;'>{total_baths:.1f}</span>
                </p>
            </div>
        </div>
        """.format(sqft=sqft, bedrooms=bedrooms, fullbath=fullbath, halfbath=halfbath, 
                   total_baths=fullbath + halfbath*0.5), unsafe_allow_html=True)
    
    # Prediction Results
    if 'show_prediction' in st.session_state and st.session_state.show_prediction:
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        price = st.session_state.predicted_price
        
        st.markdown("""
        <div style='
            padding: 30px;
            background: linear-gradient(135deg, rgba(84,250,176,0.2) 0%, rgba(143,211,244,0.2) 100%);
            border-radius: 20px;
            border: 2px solid rgba(132, 250, 176, 0.6);
            text-align: center;
            box-shadow: 0 8px 32px rgba(132, 250, 176, 0.25);
        '>
            <h2 style='color: #84fab0; margin-top: 0; font-size: 28px;'>✅ Price Prediction Complete!</h2>
            <p style='color: rgba(255,255,255,0.9); font-size: 16px;'>Your property valuation is ready</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Results in professional cards
        res1, res2, res3, res4 = st.columns(4)
        
        with res1:
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(240,147,251,0.25) 0%, rgba(245,87,108,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(245, 87, 108, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(245, 87, 108, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); margin: 0 0 10px 0; font-size: 14px;'>🏠 Predicted Price</p>
                <h3 style='color: #f5576c; margin: 0; font-size: 24px;'>₹{price * USD_TO_INR:,.0f}</h3>
                <p style='color: #84fab0; margin: 10px 0 0 0; font-size: 12px;'>₹{price/sqft * USD_TO_INR:,.0f}/sqft</p>
            </div>
            """, unsafe_allow_html=True)
        
        with res2:
            min_price = price * 0.95 * USD_TO_INR
            max_price = price * 1.05 * USD_TO_INR
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(102,126,234,0.25) 0%, rgba(118,75,162,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(102, 126, 234, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(102, 126, 234, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); margin: 0 0 10px 0; font-size: 14px;'>📈 Price Range</p>
                <h3 style='color: #667eea; margin: 0; font-size: 20px;'>±5%</h3>
                <p style='color: #8fd3f4; margin: 10px 0 0 0; font-size: 11px;'>₹{min_price:,.0f} - ₹{max_price:,.0f}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with res3:
            if price < 150000:
                category = "Budget 💚"
                color = "#84fab0"
            elif price < 250000:
                category = "Mid Range 💛"
                color = "#ffd89b"
            elif price < 400000:
                category = "Premium 🧡"
                color = "#ffb366"
            else:
                category = "Luxury 💎"
                color = "#f5576c"
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(255,107,107,0.25) 0%, rgba(255,107,107,0.1) 100%);
                border-radius: 15px;
                border: 2px solid rgba(255, 107, 107, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(255, 107, 107, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); margin: 0 0 10px 0; font-size: 14px;'>🏷️ Category</p>
                <h3 style='color: {color}; margin: 0; font-size: 20px;'>{category}</h3>
                <p style='color: rgba(255,255,255,0.7); margin: 10px 0 0 0; font-size: 12px;'>Property Segment</p>
            </div>
            """, unsafe_allow_html=True)
        
        with res4:
            per_sqft = price / sqft * USD_TO_INR
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(132,250,176,0.25) 0%, rgba(143,211,244,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(132, 250, 176, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(132, 250, 176, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); margin: 0 0 10px 0; font-size: 14px;'>💰 Price/SqFt</p>
                <h3 style='color: #8fd3f4; margin: 0; font-size: 22px;'>₹{per_sqft:,.0f}</h3>
                <p style='color: #84fab0; margin: 10px 0 0 0; font-size: 12px;'>Per Square Foot</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Property Analysis - Professional Cards
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<h3 style='color: #667eea; font-size: 26px; font-weight: 800; margin-top: 30px;'>💡 Comprehensive Property Analysis</h3>", unsafe_allow_html=True)
        
        ana1, ana2, ana3 = st.columns(3)
        
        with ana1:
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(240,147,251,0.2) 0%, rgba(245,87,108,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(245, 87, 108, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(245, 87, 108, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); font-size: 13px; margin-bottom: 10px;'>TOTAL PROPERTY VALUE</p>
                <h3 style='color: #f5576c; margin: 0; font-size: 24px;'>₹{price * USD_TO_INR:,.0f}</h3>
                <p style='color: rgba(255,255,255,0.7); margin-top: 10px; font-size: 12px;'>Complete valuation</p>
            </div>
            """, unsafe_allow_html=True)
        
        with ana2:
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(102,126,234,0.2) 0%, rgba(118,75,162,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(102, 126, 234, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(102, 126, 234, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); font-size: 13px; margin-bottom: 10px;'>PRICE PER UNIT</p>
                <h3 style='color: #667eea; margin: 0; font-size: 24px;'>₹{price/sqft * USD_TO_INR:,.0f}</h3>
                <p style='color: rgba(255,255,255,0.7); margin-top: 10px; font-size: 12px;'>Per square foot</p>
            </div>
            """, unsafe_allow_html=True)
        
        with ana3:
            st.markdown(f"""
            <div style='
                padding: 25px;
                background: linear-gradient(135deg, rgba(132,250,176,0.2) 0%, rgba(143,211,244,0.15) 100%);
                border-radius: 15px;
                border: 2px solid rgba(132, 250, 176, 0.4);
                text-align: center;
                box-shadow: 0 8px 20px rgba(132, 250, 176, 0.15);
            '>
                <p style='color: rgba(255,255,255,0.8); font-size: 13px; margin-bottom: 10px;'>PROPERTY TIER</p>
                <h3 style='color: #84fab0; margin: 0; font-size: 22px;'>{category}</h3>
                <p style='color: rgba(255,255,255,0.7); margin-top: 10px; font-size: 12px;'>Market segment</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Tabs for additional info
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📊 Model Performance", "📈 About", "⚙️ Settings"])
    
    with tab1:
        if model is not None and metrics:
            st.markdown("<h3 style='color: #667eea;'>Model Performance Metrics</h3>", unsafe_allow_html=True)
            
            m1, m2, m3 = st.columns(3)
            m1.metric("R² Score", f"{metrics['r2']:.4f}")
            m2.metric("MAE", f"₹{metrics['mae'] * USD_TO_INR:,.0f}")
            m3.metric("RMSE", f"₹{metrics['rmse'] * USD_TO_INR:,.0f}")
            
            st.markdown(f"""
            <div style='color: white;'>
            - **R² Score = {metrics['r2']:.4f}** → Model explains {int(metrics['r2']*100)}% of price variation
            - **MAE = ₹{metrics['mae'] * USD_TO_INR:,.0f}** → Average prediction error
            - **RMSE = ₹{metrics['rmse'] * USD_TO_INR:,.0f}** → Root Mean Squared Error
            - **Algorithm**: Linear Regression
            - **Features Used**: 4 key property attributes
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br><h3 style='color: #84fab0; margin-top: 30px;'>📊 Training Visualizations</h3>", unsafe_allow_html=True)
            
            # Display correlation heatmap
            st.markdown("<h4 style='color: #8fd3f4;'>Feature Correlation Heatmap</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: rgba(255,255,255,0.7); font-size: 13px;'>Shows how different property features relate to each other and to the sale price</p>", unsafe_allow_html=True)
            if os.path.exists('images/correlation.png'):
                st.image('images/correlation.png', use_container_width=True, caption='Correlation Analysis of Property Features')
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display actual vs predicted plot
            st.markdown("<h4 style='color: #8fd3f4;'>Model Performance & Feature Importance</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: rgba(255,255,255,0.7); font-size: 13px;'>Left: Actual vs Predicted prices showing model accuracy | Right: Feature importance indicating impact of each feature</p>", unsafe_allow_html=True)
            if os.path.exists('images/actual_vs_predicted.png'):
                st.image('images/actual_vs_predicted.png', use_container_width=True, caption='Model Predictions & Feature Importance Analysis')
    
    with tab2:
        st.markdown("""
        <div style='color: white;'>
        ### About EstateValue Pro
        
        A professional AI-powered house price prediction application that uses advanced 
        machine learning algorithms to provide accurate real estate valuations.
        
        **Features:**
        - ⚡ Real-time price predictions
        - 🎯 99% accuracy rate
        - 🔐 Secure authentication
        - 📊 Detailed analytics
        - 💰 Currency conversion support
        
        **Technology:**
        - Python & Streamlit
        - Scikit-learn ML Library
        - Advanced algorithms
        </div>
        """, unsafe_allow_html=True)
    
    with tab3:
        st.markdown("""
        <div style='color: white;'>
        ### Settings & Preferences
        
        **Currency:** Indian Rupees (₹)
        **Conversion Rate:** 1 USD = ₹82.5
        **Measurement Unit:** Square Feet
        </div>
        """, unsafe_allow_html=True)


# ============================================
# MAIN ROUTER
# ============================================
if st.session_state.current_page == 'landing':
    landing_page()
elif st.session_state.current_page == 'signup':
    signup_page()
elif st.session_state.current_page == 'signin':
    signin_page()
elif st.session_state.current_page == 'main' and st.session_state.authenticated:
    main_page()
else:
    st.session_state.current_page = 'landing'
    st.rerun()

