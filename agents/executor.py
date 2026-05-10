"""
Executor Agent - Calls actual APIs based on Planner's decision
"""

import sys
import os

# Add project root to path so we can import API modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apis.weather_api import WeatherAPI
from apis.news_api import NewsAPI


class ExecutorAgent:
    def __init__(self, weather_api_key=None, news_api_key=None):
        """Initialize with API keys"""
        self.weather_api = WeatherAPI(api_key=weather_api_key)
        self.news_api = NewsAPI(api_key=news_api_key)
    
    def execute(self, plan):
        """
        Execute API calls based on the plan
        
        Parameters:
            plan (dict): Contains "apis" list and "params" dict
        
        Returns:
            dict: Results from all called APIs
        """
        apis = plan.get("apis", [])
        params = plan.get("params", {})
        
        results = {}
        api_calls = []

        for api in apis:
            start = __import__("time").time()
            call_entry = {"api": api}
            result_key = api
            try:
                if api == "weather":
                    result_key = "weather"
                    city = params.get("city")
                    call_entry["params"] = {"city": city}
                    if city:
                        results[result_key] = self.weather_api.get_weather(city)
                    else:
                        results[result_key] = {
                            "success": False,
                            "error": "No city provided for weather API",
                        }

                elif api == "news":
                    result_key = "news"
                    topic = params.get("topic")
                    call_entry["params"] = {"topic": topic}
                    if topic:
                        results[result_key] = self.news_api.get_headlines(topic)
                    else:
                        results[result_key] = {
                            "success": False,
                            "error": "No topic provided for news API",
                        }

                else:
                    results[api] = {"success": False, "error": f"Unknown API: {api}"}
                    result_key = api

            except Exception as e:
                results[result_key] = {"success": False, "error": f"Executor error calling {api}: {str(e)}"}

            elapsed_ms = int((__import__("time").time() - start) * 1000)
            call_entry["response_time_ms"] = elapsed_ms
            call_entry["success"] = bool(
                isinstance(results.get(result_key), dict) and results.get(result_key).get("success")
            )
            api_calls.append(call_entry)


        return {"success": True, "api_results": results, "api_calls": api_calls}

    
    def execute_simple(self, plan):
        """Simplified version - returns readable text output"""
        results = self.execute(plan)
        
        output = []
        for api_name, result in results.items():
            if result.get("success"):
                if api_name == "weather":
                    output.append(f"Weather: {result['temperature']}°C, {result['description']}")
                elif api_name == "news":
                    headlines = result.get("headlines", [])
                    if headlines:
                        output.append(f"Top news: {headlines[0]['title']}")
                    else:
                        output.append("News: No headlines found")
            else:
                output.append(f"{api_name.title()}: {result.get('error', 'Unknown error')}")
        
        return "\n".join(output)


if __name__ == "__main__":
    print("Testing Executor Agent...")
    print("=" * 50)
    
    executor = ExecutorAgent()
    
    test_plans = [
        {"apis": ["weather"], "params": {"city": "London"}},
        {"apis": ["news"], "params": {"topic": "technology"}},
        {"apis": ["weather", "news"], "params": {"city": "Tokyo", "topic": "AI"}}
    ]
    
    for plan in test_plans:
        print(f"\nPlan: {plan}")
        print("-" * 30)
        print(executor.execute_simple(plan))