import streamlit as st
import requests
import json
from datetime import datetime
from constants import API_URL

# API Configuration
API_URL = API_URL

# Page Configuration
st.set_page_config(
    page_title="Hotel Room Service",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF6B6B;
        color: white;
        border-radius: 10px;
        padding: 10px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #ff5252;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #E3F2FD;
        margin-left: 20%;
    }
    .bot-message {
        background-color: #F5F5F5;
        margin-right: 20%;
    }
    .message-content {
        margin-top: 0.5rem;
    }
    .timestamp {
        font-size: 0.7rem;
        color: #666;
        margin-top: 0.3rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "guest_name" not in st.session_state:
    st.session_state.guest_name = ""
if "guest_id" not in st.session_state:
    st.session_state.guest_id = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_order" not in st.session_state:
    st.session_state.current_order = []

def login(name, guest_id):
    """Simple login - in production, validate against database"""
    if name and guest_id:
        st.session_state.logged_in = True
        st.session_state.guest_name = name
        st.session_state.guest_id = guest_id
        st.session_state.chat_history = []
        return True
    return False

def logout():
    """Logout and clear session"""
    st.session_state.logged_in = False
    st.session_state.guest_name = ""
    st.session_state.guest_id = ""
    st.session_state.chat_history = []
    st.session_state.current_order = []

def send_message(query, guest_id):
    """Send message to the agent API"""
    try:
        response = requests.post(
            f"{API_URL}/ask",
            json={"query": query, "guest_id": guest_id},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()["response"]
        else:
            return f"Error: Unable to process request (Status: {response.status_code})"
    except requests.exceptions.ConnectionError:
        return "❌ Error: Cannot connect to the service. Please make sure the FastAPI server is running on http://localhost:8000"
    except Exception as e:
        return f"❌ Error: {str(e)}"

def display_message(role, content, timestamp):
    """Display a chat message"""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <div style="font-weight: bold;">🙋 You</div>
            <div class="message-content">{content}</div>
            <div class="timestamp">{timestamp}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message bot-message">
            <div style="font-weight: bold;">👨‍🍳 Room Service</div>
            <div class="message-content">{content}</div>
            <div class="timestamp">{timestamp}</div>
        </div>
        """, unsafe_allow_html=True)

###########LOGIN PAGE###########
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #FF6B6B;'>🏨 Hotel Room Service</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: #666;'>Welcome to Your Premium Dining Experience</h3>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.container():
            st.markdown("### 🔐 Guest Login")
            
            guest_name = st.text_input(
                "Guest Name",
                placeholder="Enter your name",
                help="Your full name as registered"
            )
            
            guest_id = st.text_input(
                "Room Number / Guest ID",
                type="password",
                placeholder="Enter your room number",
                help="Your room number will be used as your password"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_a, col_b, col_c = st.columns([1, 2, 1])
            with col_b:
                if st.button("🚪 Login", use_container_width=True):
                    if login(guest_name, guest_id):
                        st.success(f"Welcome, {guest_name}! 🎉")
                        st.rerun()
                    else:
                        st.error("Please enter both name and room number")
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Info section
        with st.expander("ℹ️ How to use"):
            st.markdown("""
            1. Enter your **name** and **room number**
            2. Click **Login** to access room service
            3. Chat naturally with our AI assistant to:
               - Browse the menu
               - Ask about dishes and ingredients
               - Check dietary options
               - Place orders
            4. Enjoy your meal! 🍽️
            """)
        
        with st.expander("🧪 Test Credentials"):
            st.markdown("""
            **For testing:**
            - Name: `John Doe`
            - Room Number: `room101`
            
            or
            
            - Name: `Jane Smith`
            - Room Number: `room202`
            """)

############MAIN APP PAGE###########
else:
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👋 Welcome, {st.session_state.guest_name}!")
        st.markdown(f"**Room:** {st.session_state.guest_id}")
        
        st.markdown("---")
        
        st.markdown("### 🍽️ Quick Actions")
        
        if st.button("📋 View Full Menu", use_container_width=True):
            query = "Can you show me the full menu?"
            timestamp = datetime.now().strftime("%I:%M %p")
            st.session_state.chat_history.append({
                "role": "user",
                "content": query,
                "timestamp": timestamp
            })
            response = send_message(query, st.session_state.guest_id)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": timestamp
            })
            st.rerun()
        
        if st.button("🥗 Vegetarian Options", use_container_width=True):
            query = "What vegetarian options do you have?"
            timestamp = datetime.now().strftime("%I:%M %p")
            st.session_state.chat_history.append({
                "role": "user",
                "content": query,
                "timestamp": timestamp
            })
            response = send_message(query, st.session_state.guest_id)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": timestamp
            })
            st.rerun()
        
        if st.button("🍕 Pizza Menu", use_container_width=True):
            query = "Show me all pizzas"
            timestamp = datetime.now().strftime("%I:%M %p")
            st.session_state.chat_history.append({
                "role": "user",
                "content": query,
                "timestamp": timestamp
            })
            response = send_message(query, st.session_state.guest_id)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": timestamp
            })
            st.rerun()
        
        st.markdown("---")
        
        if st.button("🔄 Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
        
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 💡 Tips")
        st.info("""
        Try asking:
        - "Do you have pasta?"
        - "What's vegan?"
        - "I'd like a pizza"
        - "Show me desserts"
        - "What's under $15?"
        """)
    
    # Main chat area
    st.title("🍽️ Room Service Chat")
    st.markdown(f"**Ordering for:** Room {st.session_state.guest_id}")
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        if len(st.session_state.chat_history) == 0:
            st.markdown("""
            <div style="text-align: center; padding: 3rem; color: #666;">
                <h2>👨‍🍳 Hello! I'm your Room Service Assistant</h2>
                <p style="font-size: 1.2rem;">How can I help you today?</p>
                <p>Ask me about our menu, dietary options, or place an order!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for message in st.session_state.chat_history:
                display_message(
                    message["role"],
                    message["content"],
                    message["timestamp"]
                )
    
    # Input area at bottom
    st.markdown("---")
    
    col1, col2 = st.columns([6, 1])
    
    with col1:
        user_input = st.text_input(
            "Type your message...",
            key="user_input",
            placeholder="e.g., 'Do you have margherita pizza?' or 'I'd like to order a burger'",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send 📤", use_container_width=True)
    
    # Handle message sending
    if send_button and user_input:
        # Add user message
        timestamp = datetime.now().strftime("%I:%M %p")
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": timestamp
        })
        
        # Get response from agent
        with st.spinner("Thinking..."):
            response = send_message(user_input, st.session_state.guest_id)
        
        # Add assistant response
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": timestamp
        })
        
        st.rerun()
    
    # Popular queries section
    if len(st.session_state.chat_history) == 0:
        st.markdown("### 💬 Popular Queries")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🍕 Show me pizzas", use_container_width=True):
                query = "Show me all pizzas"
                timestamp = datetime.now().strftime("%I:%M %p")
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": query,
                    "timestamp": timestamp
                })
                response = send_message(query, st.session_state.guest_id)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": timestamp
                })
                st.rerun()
        
        with col2:
            if st.button("🥤 What drinks available?", use_container_width=True):
                query = "What drinks do you have?"
                timestamp = datetime.now().strftime("%I:%M %p")
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": query,
                    "timestamp": timestamp
                })
                response = send_message(query, st.session_state.guest_id)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": timestamp
                })
                st.rerun()
        
        with col3:
            if st.button("🍰 Show desserts", use_container_width=True):
                query = "Show me dessert options"
                timestamp = datetime.now().strftime("%I:%M %p")
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": query,
                    "timestamp": timestamp
                })
                response = send_message(query, st.session_state.guest_id)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": timestamp
                })
                st.rerun()