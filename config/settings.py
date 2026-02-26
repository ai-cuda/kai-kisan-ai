"""
KAI — Kisan AI
Central configuration file
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── AWS ──────────────────────────────────────────────────────────────────────
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

# ── Nova Model IDs ────────────────────────────────────────────────────────────
# Orchestrator + Vision: Nova 2 Pro (best reasoning + multimodal)
NOVA_PRO_MODEL_ID = "us.amazon.nova-pro-v1:0"

# Advisory Agent: Nova 2 Lite (fast + cheap for final response)
NOVA_LITE_MODEL_ID = "us.amazon.nova-lite-v1:0"

# Sonic: Voice I/O in regional languages
NOVA_SONIC_MODEL_ID = "amazon.nova-sonic-v2:0"

# Multimodal Embeddings: semantic search over crop KB
NOVA_EMBEDDING_MODEL_ID = "amazon.nova-multimodal-embedding-v1:0"

# ── Agent Settings ────────────────────────────────────────────────────────────
ORCHESTRATOR_TEMPERATURE = 0.2   # Low temp for consistent reasoning
ADVISORY_TEMPERATURE = 0.4       # Slightly warmer for natural language
MAX_TOKENS = 2048
REASONING_EFFORT = "medium"      # low | medium | high (Nova 2 extended thinking)

# ── Supported Crops ───────────────────────────────────────────────────────────
SUPPORTED_CROPS = [
    "tomato", "wheat", "rice", "cotton",
    "sugarcane", "soybean", "onion", "potato",
    "maize", "chickpea"
]

# ── Supported Indian States (for weather) ─────────────────────────────────────
STATE_COORDINATES = {
    "Maharashtra": {"lat": 19.7515, "lon": 75.7139},
    "Punjab": {"lat": 31.1471, "lon": 75.3412},
    "Uttar Pradesh": {"lat": 26.8467, "lon": 80.9462},
    "Rajasthan": {"lat": 27.0238, "lon": 74.2179},
    "Madhya Pradesh": {"lat": 22.9734, "lon": 78.6569},
    "Gujarat": {"lat": 22.2587, "lon": 71.1924},
    "Karnataka": {"lat": 15.3173, "lon": 75.7139},
    "Andhra Pradesh": {"lat": 15.9129, "lon": 79.7400},
    "Telangana": {"lat": 17.1232, "lon": 79.2088},
    "Tamil Nadu": {"lat": 11.1271, "lon": 78.6569},
    "West Bengal": {"lat": 22.9868, "lon": 87.8550},
    "Bihar": {"lat": 25.0961, "lon": 85.3131},
    "Haryana": {"lat": 29.0588, "lon": 76.0856},
    "Odisha": {"lat": 20.9517, "lon": 85.0985},
}

# ── Languages ─────────────────────────────────────────────────────────────────
SUPPORTED_LANGUAGES = {
    "hindi": "Hindi",
    "english": "English",
    "marathi": "Marathi",
    "telugu": "Telugu",
    "kannada": "Kannada",
    "tamil": "Tamil",
    "punjabi": "Punjabi",
}

# ── Weather API ───────────────────────────────────────────────────────────────
WEATHER_API_BASE = "https://api.open-meteo.com/v1/forecast"
WEATHER_PARAMS = "temperature_2m,precipitation_probability,windspeed_10m,relative_humidity_2m"
