-- Database schema for API Agent Orchestrator

-- Table for storing user queries and responses
CREATE TABLE IF NOT EXISTS queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_question TEXT NOT NULL,
    plan_json TEXT,
    final_answer TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Table for storing individual API calls
CREATE TABLE IF NOT EXISTS api_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_id INTEGER,
    api_name TEXT NOT NULL,
    api_params TEXT,
    response_json TEXT,
    success BOOLEAN,
    response_time_ms INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (query_id) REFERENCES queries(id)
);

-- Table for agent decisions
CREATE TABLE IF NOT EXISTS agent_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_id INTEGER,
    agent_name TEXT NOT NULL,
    input_text TEXT,
    output_text TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (query_id) REFERENCES queries(id)
);