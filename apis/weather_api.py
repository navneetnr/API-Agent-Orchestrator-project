import requests
import os
from datetime import datetime
from dotenv import load_dotenv

# Ensure .env is loaded when this module is imported from any working directory.
load_dotenv()


class WeatherAPI:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

    
    def get_weather(self, city, units="metric"):
        if not self.api_key:
            return {"error": "API key missing. Set OPENWEATHER_API_KEY"}
        
        try:
            response = requests.get(
                self.base_url,
                params={
                    "q": city,
                    "appid": self.api_key,
                    "units": units
                },
                timeout=10  # Don't wait forever
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "city": city,
                    "temperature": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"],
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "error": f"API returned {response.status_code}: {response.json().get('message', 'Unknown error')}"
                }
        
        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timed out"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection error. Check internet"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    def get_weather_simple(self, city):
        """
        Simplified version - just returns temperature and condition
        Useful for quick testing
        """
        result = self.get_weather(city)
        if result.get("success"):
            return f"{result['city']}: {result['temperature']}°C, {result['description']}"
        else:
            return f"Error: {result.get('error')}"


if __name__ == "__main__":
    print("Testing Weather API...")
    print("=" * 40)

    # NOTE: Do not hardcode real API keys in committed code.
    # Provide OPENWEATHER_API_KEY via your environment/.env instead.
    weather = WeatherAPI()
    
    result = weather.get_weather("London")
    print(result)
    
    print("\n" + "=" * 40)
    print(weather.get_weather_simple("New York"))