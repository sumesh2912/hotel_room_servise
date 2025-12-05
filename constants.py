from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 

CLIENT = os.getenv("MONGO_URL")
DB = os.getenv("MONGO_DB")
MENU_COL = os.getenv("MONGO_MENU_COL")
HISTORY_COL = os.getenv("MONGO_HISTORY_COL")
API_URL = os.getenv("API_URL")