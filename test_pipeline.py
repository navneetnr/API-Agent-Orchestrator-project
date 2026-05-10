"""Complete Pipeline Test - Planner → Executor → Critic → Summarizer"""

import os

from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.critic import CriticAgent
from agents.summarizer import SummarizerAgent


GROQ_KEY = os.getenv("GROQ_API_KEY")

print("=" * 60)
print("API AGENT ORCHESTRATOR - Full Pipeline Test")
print("=" * 60)

planner = PlannerAgent(api_key=GROQ_KEY)
executor = ExecutorAgent()
critic = CriticAgent()
summarizer = SummarizerAgent(api_key=GROQ_KEY)

user_question = "What's the weather in Tokyo and latest AI news?"

print(f"\n👤 User: {user_question}")
print("-" * 50)

print("\n🔮 Planner Agent...")
plan = planner.plan(user_question)
print(f"   Plan: {plan}")

print("\n⚡ Executor Agent...")
execution_output = executor.execute(plan)
results = execution_output.get("api_results", {})

for api, data in results.items():
    if data.get("success"):
        if api == "weather":
            print(f"   ✅ Weather: {data['temperature']}°C, {data['description']}")
        elif api == "news":
            headlines = data.get("headlines", [])
            if headlines:
                print(f"   ✅ News: {headlines[0]['title']}")
            else:
                print("   ⚠️ News: No headlines found")
    else:
        print(f"   ❌ {api}: {data.get('error')}")

print("\n🔍 Critic Agent...")
print(critic.criticize_simple(results))

print("\n📝 Summarizer Agent...")
response = summarizer.summarize(user_question, results)
print(f"\n🤖 Final Answer: {response}")

print("\n" + "=" * 60)
print("✅ Pipeline Complete!")

