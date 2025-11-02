from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import requests
import google.generativeai as genai

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Configure Gemini AI
genai.configure(api_key=os.environ['GEMINI_API_KEY'])
model = genai.GenerativeModel('gemini-1.5-flash')

# OpenWeatherMap API
OWM_API_KEY = os.environ['OWM_API_KEY']
OWM_BASE_URL = "https://api.openweathermap.org/data/2.5"

# Tamil Nadu cities
TAMIL_NADU_CITIES = [
    "Chennai", "Madurai", "Coimbatore", "Tiruchirappalli", "Vellore",
    "Tirunelveli", "Erode", "Thoothukudi", "Thanjavur", "Kanchipuram",
    "Viluppuram", "Aruppukkottai", "Ooty", "Chidambaram", "Gudalur",
    "Rameswaram", "Mettur", "Cumbum", "Kanniyakumari", "Uthamapalayam", "Chinnamanur"
]

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Models
class WeatherRequest(BaseModel):
    city: str
    lang: Optional[str] = "en"

class RouteWeatherRequest(BaseModel):
    start_city: str
    destination_city: str
    stops: Optional[List[str]] = []
    lang: Optional[str] = "en"

class ChatRequest(BaseModel):
    message: str
    lang: Optional[str] = "en"
    context: Optional[dict] = {}

class UserPreference(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    language: str = "en"
    notification_time: str = "08:00"
    voice_enabled: bool = True
    assistant_name: str = "Maya"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class WeatherHistory(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    city: str
    weather_data: dict
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper Functions
def get_weather_data(city: str):
    """Fetch weather data from OpenWeatherMap"""
    try:
        url = f"{OWM_BASE_URL}/weather"
        params = {
            "q": f"{city},IN",
            "appid": OWM_API_KEY,
            "units": "metric"
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logging.error(f"Error fetching weather for {city}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data for {city}")

def get_forecast_data(city: str):
    """Fetch 5-day forecast from OpenWeatherMap"""
    try:
        url = f"{OWM_BASE_URL}/forecast"
        params = {
            "q": f"{city},IN",
            "appid": OWM_API_KEY,
            "units": "metric"
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logging.error(f"Error fetching forecast for {city}: {e}")
        return None

def generate_clothing_suggestions(weather_data: dict, lang: str = "en"):
    """Generate clothing and accessory suggestions based on weather"""
    temp = weather_data['main']['temp']
    condition = weather_data['weather'][0]['main'].lower()
    humidity = weather_data['main']['humidity']
    
    suggestions = []
    
    if temp > 35:
        suggestions.append({
            "en": "It's very hot! Wear light cotton clothes and use sunscreen.",
            "ta": "மிகவும் வெப்பமாக இருக்கிறது! இலகுவான பருத்தி உடைகள் அணிந்து சன்ஸ்க்ரீன் பயன்படுத்தவும்."
        })
    elif temp > 28:
        suggestions.append({
            "en": "Hot weather. Light, breathable fabrics recommended.",
            "ta": "வெப்பமான காலநிலை. இலகுவான, சுவாச துணிகள் பரிந்துரைக்கப்படுகின்றன."
        })
    elif temp > 20:
        suggestions.append({
            "en": "Pleasant weather. Comfortable casual wear works well.",
            "ta": "இனிமையான வானிலை. வசதியான சாதாரண உடைகள் நன்றாக இருக்கும்."
        })
    elif temp > 15:
        suggestions.append({
            "en": "Cool weather. Light jacket or sweater recommended.",
            "ta": "குளிர்ச்சியான வானிலை. இலகுவான ஜாக்கெட் அல்லது ஸ்வெட்டர் பரிந்துரைக்கப்படுகிறது."
        })
    else:
        suggestions.append({
            "en": "Cold weather. Wear warm clothes and layers.",
            "ta": "குளிர்ந்த வானிலை. வெப்பமான உடைகள் மற்றும் அடுக்குகள் அணியவும்."
        })
    
    if condition == 'rain' or condition == 'drizzle':
        suggestions.append({
            "en": "Rain expected. Carry an umbrella and wear waterproof shoes.",
            "ta": "மழை எதிர்பார்க்கப்படுகிறது. குடை எடுத்துச் செல்லுங்கள் மற்றும் நீர்ப்புகா காலணிகளை அணியுங்கள்."
        })
    
    if humidity > 80:
        suggestions.append({
            "en": "High humidity. Avoid synthetic fabrics, choose cotton or linen.",
            "ta": "அதிக ஈரப்பதம். செயற்கை துணிகளைத் தவிர்க்கவும், பருத்தி அல்லது லினன் தேர்வு செய்யவும்."
        })
    
    return [s[lang] for s in suggestions]

async def get_ai_response(prompt: str, context: dict = {}):
    """Generate AI response using Gemini"""
    try:
        full_prompt = f"""
You are Maya, a friendly and intelligent weather assistant for Tamil Nadu. You can speak both Tamil and English fluently.

Context: {context}

User message: {prompt}

Provide a natural, helpful, and friendly response. Keep it conversational and personalized.
"""
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        logging.error(f"Error generating AI response: {e}")
        return "I'm having trouble understanding right now. Could you try again?"

# Routes
@api_router.get("/")
async def root():
    return {"message": "Tamil Nadu Weather Assistant API", "status": "active"}

@api_router.get("/cities")
async def get_cities():
    """Get list of supported Tamil Nadu cities"""
    return {"cities": TAMIL_NADU_CITIES}

@api_router.post("/weather")
async def get_weather(request: WeatherRequest):
    """Get current weather for a city"""
    weather_data = get_weather_data(request.city)
    
    # Store in history
    history = WeatherHistory(
        city=request.city,
        weather_data=weather_data
    )
    doc = history.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.weather_history.insert_one(doc)
    
    # Generate suggestions
    suggestions = generate_clothing_suggestions(weather_data, request.lang)
    
    return {
        "weather": weather_data,
        "suggestions": suggestions,
        "city": request.city
    }

@api_router.post("/weather/route")
async def get_route_weather(request: RouteWeatherRequest):
    """Get weather for multiple cities along a route"""
    cities = [request.start_city] + request.stops + [request.destination_city]
    route_weather = []
    
    for city in cities:
        try:
            weather_data = get_weather_data(city)
            route_weather.append({
                "city": city,
                "weather": weather_data,
                "suggestions": generate_clothing_suggestions(weather_data, request.lang)
            })
        except Exception as e:
            logging.error(f"Error fetching weather for {city}: {e}")
            continue
    
    return {"route": route_weather}

@api_router.post("/chat")
async def chat(request: ChatRequest):
    """Chat with AI assistant"""
    response = await get_ai_response(request.message, request.context)
    return {"response": response, "lang": request.lang}

@api_router.post("/preferences")
async def save_preferences(prefs: UserPreference):
    """Save user preferences"""
    doc = prefs.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    # Update or insert
    await db.preferences.update_one(
        {"id": prefs.id},
        {"$set": doc},
        upsert=True
    )
    return {"status": "saved", "preferences": prefs}

@api_router.get("/preferences/{pref_id}")
async def get_preferences(pref_id: str):
    """Get user preferences"""
    prefs = await db.preferences.find_one({"id": pref_id}, {"_id": 0})
    if prefs:
        return prefs
    return {"language": "en", "assistant_name": "Maya", "voice_enabled": True}

@api_router.get("/forecast/{city}")
async def get_forecast(city: str, lang: str = "en"):
    """Get 5-day weather forecast for a city"""
    forecast_data = get_forecast_data(city)
    if not forecast_data:
        raise HTTPException(status_code=500, detail="Failed to fetch forecast")
    
    return {"forecast": forecast_data, "city": city}

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()