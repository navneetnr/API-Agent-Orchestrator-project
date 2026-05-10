
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
import time
import asyncio
from datetime import datetime
import sys
import os

from dotenv import load_dotenv

# Load .env from the repository root (OAS/.env)
# Ensures backend/main.py works even when started from backend/ directory.
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(dotenv_path=_env_path)

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.critic import CriticAgent
from agents.summarizer import SummarizerAgent
from database.db_handler import DatabaseHandler

# Debug: verify env var is visible to this running process
groq_key = os.getenv("GROQ_API_KEY")
print("GROQ KEY:", groq_key)
# (Intentionally no additional env lookup here)



# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Multi-Agent Orchestrator API",
    description="API for multi-agent LLM system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ExecutionRequest(BaseModel):
    query: str
    temperature: float = 0.7
    max_tokens: int = 1000
    api_key: Optional[str] = None

class ExecutionResponse(BaseModel):
    status: str
    final_answer: str
    agent_steps: List[Dict[str, Any]]
    api_calls: List[Dict[str, Any]]
    execution_time: float
    total_tokens_used: int

# Initialize agents and database
planner = PlannerAgent()
executor = ExecutorAgent()
critic = CriticAgent()
summarizer = SummarizerAgent()
db_handler = DatabaseHandler()

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    logger.info("Initializing database...")
    # DatabaseHandler initializes tables in __init__
    try:
        init_fn = getattr(db_handler, "init_db", None)
        if callable(init_fn):
            init_fn()
    except Exception:
        # Avoid failing the server due to db init edge cases
        logger.exception("Database initialization failed")
    logger.info("Database initialized")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Multi-Agent Orchestrator API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/execute", response_model=ExecutionResponse)
async def execute(request: ExecutionRequest, background_tasks: BackgroundTasks):
    """
    Execute multi-agent orchestration for the given query
    
    Args:
        request: Execution request with query and parameters
        background_tasks: Background tasks for async operations
    
    Returns:
        ExecutionResponse with results
    """
    start_time = time.time()
    agent_steps = []
    api_calls = []
    total_tokens = 0
    
    try:
        logger.info(f"Received query: {request.query}")
        
        # Step 1: Planner Agent - Decide which APIs to use
        logger.info("Step 1: Running Planner Agent...")
        plan = planner.plan(request.query)
        agent_steps.append({
            "agent": "Planner",
            "action": "API Planning",
            "result": plan,
            "timestamp": datetime.now().isoformat()
        })
        total_tokens += plan.get("tokens_used", 0)
        logger.info(f"Plan: {plan}")
        
        # Step 2: Executor Agent - Call the selected APIs
        logger.info("Step 2: Running Executor Agent...")
        execution_results = executor.execute(plan)
        for api_call in execution_results.get("api_calls", []):
            api_calls.append(api_call)
        
        agent_steps.append({
            "agent": "Executor",
            "action": "API Execution",
            "result": {
                "apis_called": len(execution_results.get("api_calls", [])),
                "status": execution_results.get("status", "completed")
            },
            "timestamp": datetime.now().isoformat()
        })
        total_tokens += execution_results.get("tokens_used", 0)
        logger.info(f"Executed {len(execution_results.get('api_calls', []))} API calls")
        
        # Step 3: Critic Agent - Validate results
        logger.info("Step 3: Running Critic Agent...")
        validation = critic.criticize(execution_results)
        agent_steps.append({
            "agent": "Critic",
            "action": "Result Validation",
            "result": validation,
            "timestamp": datetime.now().isoformat()
        })
        total_tokens += validation.get("tokens_used", 0)
        logger.info(f"Validation result: {validation}")
        
        # Step 4: Summarizer Agent - Generate final answer
        # SummarizerAgent.summarize(user_question, results)
        # It expects the raw executor results.
        final_answer = summarizer.summarize(
            request.query,
            execution_results
        )
        logger.info("Step 4: Running Summarizer Agent...")
        agent_steps.append({
            "agent": "Summarizer",
            "action": "Answer Generation",
            "result": final_answer,
            "timestamp": datetime.now().isoformat()
        })
        # SummarizerAgent returns a string (or an error string), not a dict.
        # Keep token accounting best-effort.
        if isinstance(final_answer, dict):
            total_tokens += final_answer.get("tokens_used", 0)
        logger.info("Answer generation completed")
        
        execution_time = time.time() - start_time
        
        # Log execution to database
        # DatabaseHandler in this repo exposes save_query/save_api_log/save_agent_log
        # Use best-effort logging without requiring a log_execution method.
        def _log_to_db():
            try:
                query_id = db_handler.save_query(request.query, plan, final_answer if isinstance(final_answer, str) else final_answer.get("answer", ""))
                # We don't have a tokens/response_time field in save_api_log consistently, so store 0.
                for api_name, result in execution_results.items():
                    db_handler.save_api_log(
                        query_id,
                        api_name,
                        {},
                        result,
                        bool(result.get("success", False)) if isinstance(result, dict) else False,
                        0,
                    )
            except Exception:
                logger.exception("Failed to log execution to database")

        background_tasks.add_task(_log_to_db)
        
        logger.info(f"Execution completed in {execution_time:.2f}s")
        
        # SummarizerAgent returns a string (or error string)
        final_text = final_answer if isinstance(final_answer, str) else final_answer.get("answer", "")

        return ExecutionResponse(
            status="success",
            final_answer=final_text,
            agent_steps=agent_steps,
            api_calls=api_calls,
            execution_time=execution_time,
            total_tokens_used=total_tokens
        )
    
    except Exception as e:
        logger.error(f"Error during execution: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def get_history(limit: int = 10):
    """Get execution history"""
    try:
        history = db_handler.get_execution_history(limit)
        return {"status": "success", "history": history}
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Get execution statistics"""
    try:
        stats = db_handler.get_statistics()
        return {"status": "success", "stats": stats}
    except Exception as e:
        logger.error(f"Error retrieving stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
