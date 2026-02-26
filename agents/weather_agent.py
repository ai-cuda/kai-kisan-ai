"""
KAI Weather Agent — Integrates weather data with farming advice
"""
from strands import Agent
from strands.models import BedrockModel
from config.settings import AWS_REGION, NOVA_LITE_MODEL_ID, ADVISORY_TEMPERATURE
from tools.weather_tools import get_weather_forecast


WEATHER_SYSTEM_PROMPT = """You are KAI's weather and farming timing specialist.
You analyze weather forecasts and give practical farming advice for Indian farmers.

Your key responsibilities:
1. Determine best days for spraying pesticides/fungicides (avoid rainy/windy days)
2. Advise on irrigation needs based on rainfall
3. Alert about conditions that worsen crop diseases (high humidity, fog, etc.)
4. Suggest timing for field operations (ploughing, harvesting, sowing)

Weather rules for Indian farming:
- Do NOT spray if rain expected within 4-6 hours
- Do NOT spray if wind > 15 km/h (spray drift risk)
- Best spray time: early morning (6-9 AM) or evening (4-7 PM), not midday
- High humidity (>80%) + warm temperatures = high fungal disease risk
- Alert farmers during fog/mist periods (disease spread risk)

Always give a clear YES/NO/WAIT recommendation for spraying."""


class WeatherAgent:
    """
    Fetches weather data and provides farming-specific timing advice.
    """

    def __init__(self):
        self.model = BedrockModel(
            model_id=NOVA_LITE_MODEL_ID,  # Lite is enough for weather interpretation
            region_name=AWS_REGION,
            temperature=ADVISORY_TEMPERATURE,
            streaming=False,
        )
        self.agent = Agent(
            model=self.model,
            system_prompt=WEATHER_SYSTEM_PROMPT,
            tools=[get_weather_forecast],
        )

    def get_spray_recommendation(self, location: str, treatment_type: str = "fungicide") -> str:
        """
        Get weather-based spray timing recommendation.
        
        Args:
            location: Indian state or city
            treatment_type: Type of treatment (fungicide, pesticide, fertilizer)
        
        Returns:
            Clear spray timing recommendation
        """
        query = f"""
Get the 3-day weather forecast for {location} and advise:
1. Can the farmer spray {treatment_type} today? YES/NO/WAIT
2. What is the best day in the next 3 days to spray?
3. What time of day is best to spray?
4. Any weather-related disease risk alerts for the next 3 days?

Be direct and simple — this farmer needs a quick, clear answer.
"""
        response = self.agent(query)
        return str(response)

    def get_farming_calendar_advice(self, location: str, crop: str) -> str:
        """
        Get weather-based farming calendar advice for next week.
        """
        query = f"""
Get 7-day weather forecast for {location}.
Based on the forecast, advise the {crop} farmer on:
1. Field operations possible this week (irrigation, spraying, harvesting)
2. Days to avoid outdoor work (heavy rain, extreme heat)
3. Any urgent weather alerts (frost, heat wave, heavy rainfall)
"""
        response = self.agent(query)
        return str(response)
