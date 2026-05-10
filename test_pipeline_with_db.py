"""Complete Pipeline Test with Database Logging."""

import os
import sys
import time

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.critic import CriticAgent
from agents.summarizer import SummarizerAgent
from database.db_handler import DatabaseHandler


GROQ_KEY = os.getenv("GROQ_API_KEY")

print("=" * 60)
print("API AGENT ORCHESTRATOR - Full Pipeline Test WITH DATABASE")
print("=" * 60)

planner = PlannerAgent(api_key=GROQ_KEY)
executor = ExecutorAgent()
critic = CriticAgent()
summarizer = SummarizerAgent(api_key=GROQ_KEY)
db = DatabaseHandler()


test_questions = [
    "What's the weather in London?",
    "Give me technology news",
    "What's the weather in Tokyo and latest AI news?",
]

for user_question in test_questions:
    print(f"\n{'=' * 60}")
    print(f"👤 User: {user_question}")
    print("-" * 50)

    print("🔮 Planner Agent...")
    plan = planner.plan(user_question)
    print(f"   Plan: {plan}")

    print("⚡ Executor Agent...")
    _start_time = time.time()
    execution_output = executor.execute(plan)
    results = execution_output.get("api_results", {})

    for api, data in results.items():
        if data.get("success"):
            if api == "weather":
                print(f"   ✅ Weather: {data['temperature']}°C, {data['description']}")
            elif api == "news":
                headlines = data.get("headlines", [])
                if headlines:
                    print(f"   ✅ News: {headlines[0]['title'][:60]}...")
                else:
                    print("   ⚠️ News: No headlines found")
        else:
            print(f"   ❌ {api}: {data.get('error')}")

    print("🔍 Critic Agent...")
    print(critic.criticize_simple(results))

    print("📝 Summarizer Agent...")
    response = summarizer.summarize(user_question, results)
    print(f"\n🤖 Final Answer: {response}")

    print("\n💾 Saving to database...")
    query_id = db.save_query(user_question, plan, response)
    print(f"   Saved to database (Query ID: {query_id})")

    for api_name, result in results.items():
        db.save_api_log(
            query_id,
            api_name,
            plan.get("params", {}),
            result,
            bool(result.get("success", False)),
            0,
        )

    db.save_agent_log(query_id, "Planner", user_question, str(plan))
    db.save_agent_log(query_id, "Summarizer", str(results), response)

print("\n" + "=" * 60)
print("📜 RECENT QUERY HISTORY")
print("=" * 60)

history = db.get_history(5)
for h in history:
    print(f"\n🆔 {h['id']} - {h['timestamp'][:19]}")
    print(f"   Q: {h['question'][:60]}...")
    print(f"   A: {h['answer'][:80]}...")

print("\n" + "=" * 60)
print("✅ Pipeline Complete! Database logs saved.")

