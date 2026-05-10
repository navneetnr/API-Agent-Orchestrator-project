"""
Database Handler - All SQLite operations
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "agent_orchestrator.db")


class DatabaseHandler:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_tables()
    
    def init_tables(self):
        """Create tables if they don't exist"""
        with open(os.path.join(os.path.dirname(__file__), "schema.sql"), "r") as f:
            schema = f.read()
        
        conn = sqlite3.connect(self.db_path)
        conn.executescript(schema)
        conn.commit()
        conn.close()
    
    def save_query(self, user_question, plan, final_answer):
        """Save user query and return query_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO queries (user_question, plan_json, final_answer, timestamp)
            VALUES (?, ?, ?, ?)
        """, (user_question, json.dumps(plan), final_answer, datetime.now()))
        
        query_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return query_id
    
    def save_api_log(self, query_id, api_name, params, response, success, response_time):

        """Log individual API call"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO api_logs (query_id, api_name, api_params, response_json, success, response_time_ms)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (query_id, api_name, json.dumps(params), json.dumps(response), success, response_time))
        
        conn.commit()
        conn.close()
    
    def save_agent_log(self, query_id, agent_name, input_text, output_text):
        """Log agent decision"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO agent_logs (query_id, agent_name, input_text, output_text, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (query_id, agent_name, input_text[:500], output_text[:500], datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_history(self, limit=10):
        """Get recent queries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, user_question, final_answer, timestamp
            FROM queries
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [{"id": r[0], "question": r[1], "answer": r[2], "timestamp": r[3]} for r in results]
    
    def get_query_details(self, query_id):
        """Get full details of a query including API logs"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get query
        cursor.execute("SELECT * FROM queries WHERE id = ?", (query_id,))
        query = cursor.fetchone()
        
        # Get API logs
        cursor.execute("SELECT * FROM api_logs WHERE query_id = ?", (query_id,))
        api_logs = cursor.fetchall()
        
        # Get agent logs
        cursor.execute("SELECT * FROM agent_logs WHERE query_id = ?", (query_id,))
        agent_logs = cursor.fetchall()
        
        conn.close()
        
        return {
            "query": query,
            "api_logs": api_logs,
            "agent_logs": agent_logs
        }


# Quick test
if __name__ == "__main__":
    db = DatabaseHandler()
    print("✅ Database initialized at:", DB_PATH)
    
    # Test save
    query_id = db.save_query("Test question", {"apis": ["test"]}, "Test answer")
    print(f"✅ Saved test query with ID: {query_id}")
    
    history = db.get_history()
    print(f"✅ History: {history}")