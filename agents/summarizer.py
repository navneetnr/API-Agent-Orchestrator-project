"""
Summarizer Agent - Uses LLM to combine API results into natural response
"""

import json
import os
from groq import Groq
from dotenv import load_dotenv

# Ensure .env is loaded when this agent is imported from any working directory.
load_dotenv()





class SummarizerAgent:
    def __init__(self, api_key: str | None = None):
        # Prefer explicitly provided key, otherwise fall back to GROQ_API_KEY from environment.
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key) if self.api_key else None

    
    def summarize(self, user_question, results):
        """Generate a natural language response from API results."""
        if not self.client:
            return "Error: Groq API key missing. Cannot generate summary."

        # If no APIs were called, treat it as a general knowledge question.
        # Your current pipeline only fetches weather/news; planner may return empty apis.
        if not results:
            prompt = f"""
You are a helpful assistant. Answer the user's question directly.

User question: "{user_question}"

Instructions:
- Answer clearly and concisely.
- If you are uncertain, say so.

Response:
"""
        else:
            prompt = f"""
You are a helpful assistant. Based on the API results below, answer the user's question.

User question: "{user_question}"

API results:
{json.dumps(results, indent=2)}

Instructions:
- Write a natural, conversational response
- Include all relevant information from the API results
- If an API failed, mention that politely
- Keep it concise (2-3 sentences max)
- Do NOT mention JSON or API technical details

Response:
"""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating summary: {str(e)}"

    
    def summarize_fallback(self, user_question, results):
        """Fallback when LLM is unavailable - simple template"""
        output_parts = []
        
        for api_name, result in results.items():
            if result.get("success"):
                if api_name == "weather":
                    output_parts.append(f"{result['city']} is {result['temperature']}°C with {result['description']}")
                elif api_name == "news":
                    headlines = result.get("headlines", [])
                    if headlines:
                        output_parts.append(f"Top news: {headlines[0]['title']}")
            else:
                output_parts.append(f"Could not fetch {api_name} data")
        
        if output_parts:
            return "Based on the data: " + ". ".join(output_parts) + "."
        else:
            return "I couldn't retrieve the information you requested."


# Quick test
if __name__ == "__main__":
    print("Testing Summarizer Agent...")
    print("=" * 40)
    
    summarizer = SummarizerAgent()
    
    test_results = {
        "weather": {
            "success": True,
            "city": "London",
            "temperature": 15,
            "description": "few clouds"
        },
        "news": {
            "success": True,
            "headlines": [{"title": "AI Breakthrough Announced"}]
        }
    }
    
    response = summarizer.summarize("What's the weather and news in London?", test_results)
    print(f"\nResponse:\n{response}")