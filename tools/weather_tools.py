"""
KAI Weather Tools — integrates Open-Meteo for free, no-key weather data
"""
import requests
from strands import tool
from config.settings import WEATHER_API_BASE, WEATHER_PARAMS, STATE_COORDINATES


def get_coordinates_for_location(location: str) -> tuple[float, float]:
    """Get lat/lon for an Indian state or city. Falls back to Maharashtra."""
    for state, coords in STATE_COORDINATES.items():
        if state.lower() in location.lower():
            return coords["lat"], coords["lon"]
    # Default: Maharashtra
    return 19.7515, 75.7139


@tool
def get_weather_forecast(location: str, days: int = 3) -> str:
    """
    Get weather forecast for a farming location in India.
    
    Args:
        location: City or state in India (e.g., "Nashik, Maharashtra" or "Punjab")
        days: Number of forecast days (1-7)
    
    Returns:
        Weather summary with farming-specific advice on spray timing.
    """
    lat, lon = get_coordinates_for_location(location)
    
    try:
        resp = requests.get(
            WEATHER_API_BASE,
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,windspeed_10m_max",
                "hourly": "relative_humidity_2m",
                "timezone": "Asia/Kolkata",
                "forecast_days": min(days, 7),
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        min_temps = daily.get("temperature_2m_min", [])
        rain_sum = daily.get("precipitation_sum", [])
        rain_prob = daily.get("precipitation_probability_max", [])
        wind = daily.get("windspeed_10m_max", [])
        
        lines = [f"📍 Weather Forecast for {location} ({days}-day):"]
        spray_advice = []
        
        for i in range(min(days, len(dates))):
            rain = rain_sum[i] if i < len(rain_sum) else 0
            prob = rain_prob[i] if i < len(rain_prob) else 0
            w = wind[i] if i < len(wind) else 0
            tmax = max_temps[i] if i < len(max_temps) else "N/A"
            tmin = min_temps[i] if i < len(min_temps) else "N/A"
            
            lines.append(
                f"  {dates[i]}: {tmin}°C – {tmax}°C | "
                f"Rain: {rain:.1f}mm ({prob}% chance) | Wind: {w:.0f} km/h"
            )
            
            # Spray timing logic
            if prob > 60 or rain > 5:
                spray_advice.append(f"❌ {dates[i]}: Avoid spraying — high rain risk ({prob}%)")
            elif w > 20:
                spray_advice.append(f"⚠️  {dates[i]}: Caution — high winds ({w:.0f} km/h), spray may drift")
            else:
                spray_advice.append(f"✅ {dates[i]}: Good day for spraying (low rain, manageable wind)")
        
        lines.append("\n🌾 Spray Timing Advice:")
        lines.extend(spray_advice)
        
        return "\n".join(lines)
    
    except requests.RequestException as e:
        return f"Weather service unavailable: {str(e)}. Please check weather manually before spraying."
