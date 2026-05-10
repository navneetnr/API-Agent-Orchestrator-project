# Refactor Cleanup Plan (Maintainability + Interview Quality)

## Step 1 — Add standardized JSON contracts (MUST)
- Create `agents/schemas.py` with predictable request/response shapes:
  - PlannerOutput
  - ExecutorOutput
  - APIResult per API
  - SummarizerOutput
  - Error formats

## Step 2 — Update Planner
- Ensure `agents/planner.py` always returns PlannerOutput.
- Improve prompt examples and robustness for messy inputs.

## Step 3 — Update Executor
- Ensure `agents/executor.py` uses the standardized schema.
- Wrap each API call, measure per-call execution time.

## Step 4 — Update Summarizer
- Ensure `agents/summarizer.py` returns SummarizerOutput JSON (no raw string).
- Integrate fallback cleanly.

## Step 5 — Remove hardcoded API keys
- Update `apis/weather_api.py` and `apis/news_api.py` so no secrets appear in `__main__` tests.

## Step 6 — Fix Critic (schema alignment)
- Update `agents/critic.py` to validate the new executor results contract.

## Step 7 — Isolate DB logging
- Refactor `database/db_handler.py` (or split to `database/logging.py`) so CRUD and logging utilities are separate.
- Fix missing methods referenced by backend (`get_execution_history`, `get_statistics`).

## Step 8 — Create orchestrator/service layer
- New `backend/orchestrator.py` to run planner→executor→critic→summarizer and return final structured response + logging metadata.

## Step 9 — Clean up backend/main.py
- Reduce orchestration logic; delegate to orchestrator.
- Fix `/history` and `/stats` endpoints.

## Step 10 — Clean up frontend/app.py
- Remove business logic from Streamlit.
- Call orchestrator backend (or backend `/execute`) and render results.

## Step 11 — Testing
- Run `python test_pipeline.py` and `python test_pipeline_with_db.py`.
- Run backend and Streamlit, then fix any mismatches.

---

## Progress
- [x] Step 1 — Add standardized JSON contracts (MUST)

- [x] Step 2 — Update Planner

- [ ] Step 3 — Update Executor
- [ ] Step 4 — Update Summarizer
- [ ] Step 5 — Remove hardcoded API keys
- [ ] Step 6 — Fix Critic (schema alignment)
- [ ] Step 7 — Isolate DB logging
- [ ] Step 8 — Create orchestrator/service layer
- [ ] Step 9 — Clean up backend/main.py
- [ ] Step 10 — Clean up frontend/app.py
- [ ] Step 11 — Testing

