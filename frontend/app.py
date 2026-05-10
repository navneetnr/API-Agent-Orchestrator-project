"""
Streamlit Web UI for API Agent Orchestrator
"""

import streamlit as st
import sys
import os
import time

from dotenv import load_dotenv
load_dotenv()


# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.critic import CriticAgent
from agents.summarizer import SummarizerAgent
from database.db_handler import DatabaseHandler

# Your Groq API key
GROQ_KEY = os.getenv("GROQ_API_KEY")



# Page config
st.set_page_config(
    page_title="API Agent Orchestrator",
    page_icon="🤖",
    layout="wide"
)

# Title
st.title("🤖 API Agent Orchestrator")
st.markdown("*An agentic AI system that plans, executes, and summarizes API calls*")

# Initialize agents
@st.cache_resource
def init_agents():
    return {
        "planner": PlannerAgent(api_key=GROQ_KEY),
        "executor": ExecutorAgent(),
        "critic": CriticAgent(),
        "summarizer": SummarizerAgent(api_key=GROQ_KEY),
        "db": DatabaseHandler()
    }

agents = init_agents()

# Sidebar
with st.sidebar:
    st.header("📊 System Status")
    st.success("✅ All agents ready")
    
    st.header("📜 History")
    history = agents["db"].get_history(5)
    for h in history:
        if st.button(f"🆔 {h['id']}: {h['question'][:30]}...", key=str(h['id'])):
            st.session_state.user_input = h['question']

# Main chat interface
st.header("💬 Ask me anything")

# Chat input
user_question = st.text_input(
    "Your question:", 
    key="user_input", 
    placeholder="e.g., What's the weather in Tokyo and latest AI news?"
)

if st.button("🚀 Send", type="primary") and user_question:
    with st.spinner("Processing your request..."):
        # Create columns for agent steps
        col1, col2, col3, col4 = st.columns(4)
        
        # Step 1: Plan
        with col1:
            st.subheader("🔮 Planner")
            plan = agents["planner"].plan(user_question)
            st.json(plan)
        
        # Step 2: Execute
        with col2:
            st.subheader("⚡ Executor")
            start_time = time.time()
            results = agents["executor"].execute(plan)
            for api, data in results.items():
                print("DEBUG api:", api, "type(data):", type(data), "value:", data)

                if isinstance(data, dict) and data.get("success"):
                    if api == "weather":
                        st.success(f"🌤️ {data['temperature']}°C, {data['description']}")
                    elif api == "news":
                        headlines = data.get("headlines", [])
                        if headlines:
                            st.success(f"📰 {headlines[0]['title'][:50]}...")
                        else:
                            st.info("📰 No news found")
                else:
                    # If data isn't a dict (e.g., bool), surface it safely
                    if isinstance(data, dict):
                        st.error(f"❌ {api}: {data.get('error')}")
                    else:
                        st.error(f"❌ {api}: {data}")

        
        # Step 3: Critic
        with col3:
            st.subheader("🔍 Critic")
            # Executor returns a wrapper: {"success": bool, "api_results": {...}, "api_calls": [...]}
            api_results = results.get("api_results", results)
            critique = agents["critic"].criticize_simple(api_results)
            if "✅" in critique:
                st.success(critique)
            else:
                st.warning(critique)

        
        # Step 4: Summarize
        with col4:
            st.subheader("📝 Summarizer")
            response = agents["summarizer"].summarize(user_question, results)
            st.info("✅ Response ready")
        
        # Final answer
        st.header("📋 Final Answer")
        st.markdown(f"> {response}")
        
        # Save to database
        query_id = agents["db"].save_query(user_question, plan, response)
        st.caption(f"💾 Saved to database (ID: {query_id})")
        
        # Log API calls with error handling
        if results and isinstance(results, dict):
            for api_name, result in results.items():
                if isinstance(result, dict):
                    success = result.get("success", False)
                else:
                    success = False
                    result = {"success": False, "error": f"Invalid response type: {type(result)}"}

                agents["db"].save_api_log(
                    query_id,
                    api_name,
                    plan.get("params", {}),
                    result,
                    success,
                    0,
                )


# Footer
st.markdown("---")
st.caption("⚡ Built with Groq LLM | 🌤️ OpenWeatherMap | 📰 NewsAPI | 🗄️ SQLite")