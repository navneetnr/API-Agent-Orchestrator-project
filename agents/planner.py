"""Planner Agent - Uses Groq to decide which APIs to call.

Contract: always return a predictable JSON object.
"""

import json
import os

try:
    from groq import Groq  # type: ignore
except ModuleNotFoundError:  # pragma: no cover
    Groq = None



class PlannerAgent:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key) if self.api_key else None

    def plan(self, user_question: str) -> dict:
        if not self.client:
            return {
                "success": False,
                "apis": [],
                "params": {},
                "error": "Groq API key missing. Set GROQ_API_KEY",
            }

        available_apis = {
            "weather": "Get current temperature, conditions for a city. Needs parameter: city",
            "news": "Get top news headlines for a topic. Needs parameter: topic",
        }

        prompt = f"""
You are a planner agent. Your job is to decide which APIs to call for a user's question.

Available APIs (only choose from these):
{json.dumps(available_apis, indent=2)}

User question: "{user_question}"

Decide which APIs are needed.
Return ONLY valid JSON in this exact format:
{{
  "success": true/false,
  "apis": ["api1", "api2"],
  "params": {{"city": "...", "topic": "..."}},
  "error": "...optional"
}}

Rules:
- If question asks for weather, include "weather" in apis and extract city name in params
- If question asks for news, include "news" in apis and extract topic in params
- If question asks for both, include both
- If question does not map to supported APIs, return "success": true with empty "apis" and empty params object
- Extract city names and topics from the question (best-effort; trim punctuation)
- Return ONLY JSON, no other text

Examples (input can be messy; extract the right intent/fields):

Question: "temperature in Delhi"
Output: {{"success": true, "apis": ["weather"], "params": {{"city": "Delhi"}}}}

Question: "is it raining in Mumbai?"
Output: {{"success": true, "apis": ["weather"], "params": {{"city": "Mumbai"}}}}

Question: "capital city of Japan"
Output: {{"success": true, "apis": [], "params": {{}}}}

Question: "Tell me tech news"
Output: {{"success": true, "apis": ["news"], "params": {{"topic": "technology"}}}}

Question: "latest AI news"
Output: {{"success": true, "apis": ["news"], "params": {{"topic": "AI"}}}}

Question: "Weather in Tokyo and latest AI news"
Output: {{"success": true, "apis": ["weather", "news"], "params": {{"city": "Tokyo", "topic": "AI"}}}}
"""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a planner agent. Return ONLY valid JSON."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=250,
            )

            llm_output = response.choices[0].message.content.strip()
            parsed = json.loads(llm_output)

            if not isinstance(parsed, dict):
                return {
                    "success": False,
                    "apis": [],
                    "params": {},
                    "error": "Planner returned non-object JSON",
                    "raw": llm_output,
                }

            apis = parsed.get("apis")
            params = parsed.get("params")

            if apis is None or not isinstance(apis, list):
                return {
                    "success": False,
                    "apis": [],
                    "params": params if isinstance(params, dict) else {},
                    "error": "Invalid or missing 'apis' field",
                    "raw": llm_output,
                }

            if params is None:
                params = {}
            if not isinstance(params, dict):
                params = {}

            # If model forgot to set success, infer from presence of apis.
            success = parsed.get("success")
            if isinstance(success, bool):
                normalized_success = success
            else:
                normalized_success = True

            return {
                "success": normalized_success,
                "apis": apis,
                "params": params,
            }

        except json.JSONDecodeError:
            return {
                "success": False,
                "apis": [],
                "params": {},
                "error": "Failed to parse LLM response as JSON",
            }
        except Exception as e:
            return {
                "success": False,
                "apis": [],
                "params": {},
                "error": f"Groq error: {str(e)}",
            }

    def plan_simple(self, user_question: str) -> str:
        result = self.plan(user_question)
        if not result.get("success"):
            return f"Error: {result.get('error', 'Unknown error')}"

        apis = result.get("apis", [])
        params = result.get("params", {})

        if not apis:
            return "No APIs identified for this question"

        output = f"Question: '{user_question}'\n"
        output += f"APIs needed: {', '.join(apis)}\n"
        output += f"Extracted params: {params}"
        return output


if __name__ == "__main__":
    print("Testing Planner Agent (Groq - Free & Fast)...")
    print("=" * 50)

    planner = PlannerAgent()

    test_questions = [
        "What's the weather in London?",
        "Give me tech news",
        "Weather in Tokyo and latest AI news",
    ]

    for question in test_questions:
        print(f"\nQuestion: {question}")
        print("-" * 30)
        print(planner.plan_simple(question))
        print()

    print("=" * 50)
    print("Full JSON output example:")
    print(json.dumps(planner.plan(test_questions[0]), indent=2))

