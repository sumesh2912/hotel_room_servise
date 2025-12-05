Hotel Room Service AI Agent
An intelligent room service chatbot powered by Google's Gemini AI that handles natural language orders, manages dietary preferences, and provides a seamless guest experience through a beautiful Streamlit interface.

AI-Powered Interactions
- Natural Language Processing: Understands conversational queries like "Do you have margherita pizza?"
- Smart Menu Search: Automatically searches the database for items, categories, and dietary options
- Context-Aware Responses: Maintains conversation flow for clarifications and follow-ups
- Multi-turn Conversations: Handles complex ordering scenarios with multiple items

Technical Features:
Function Calling: Gemini AI tools for database operations
RESTful API: FastAPI backend with async support
Error Handling: Graceful fallbacks and user-friendly error messages
Scalable Architecture: Modular design for easy extensions

Backend:
FastAPI: High-performance async web framework
Google Gemini 2.0: Advanced AI for natural language understanding
MongoDB: NoSQL database for menu and order management
PyMongo: MongoDB driver for Python

Frontend:
Streamlit: Interactive web application framework
Custom CSS: Hotel-themed responsive design

AI/ML:
Gemini 2.0 Flash: Function calling and conversational AI
Tool Integration: Custom functions for menu search and order placement

Setup Steps:

1. Clone the Repository
git clone https://github.com/sumesh2912/hotel_room_servise.git

2. Create Virtual Environment
python -m venv .venv
.venv\Scripts\activate

3. Install Dependencies
pip install requirements.txt

4. Run the Fastapi
streamlit run streamlit_app.py
