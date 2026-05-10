# 🤖 Multi-Agent Orchestrator System (OAS)

A sophisticated multi-agent system that leverages Large Language Models (LLMs) and external APIs to provide intelligent, automated answers to user queries.

## 📋 Overview

The Multi-Agent Orchestrator System (OAS) is designed with a modular architecture where multiple specialized agents work together in a pipeline:

1. **Planner Agent** 📋 - Analyzes user queries and decides which APIs to use
2. **Executor Agent** 🔧 - Calls the selected APIs to fetch real-time data
3. **Critic Agent** 🔍 - Validates and evaluates the results
4. **Summarizer Agent** ✍️ - Generates comprehensive final answers

## 🏗️ Project Structure

```
OAS/
├── frontend/
│   └── app.py                 # Streamlit web interface
│
├── backend/
│   └── main.py                # FastAPI server & orchestration logic
│
├── agents/
│   ├── planner.py             # Agent 1: Decision making
│   ├── executor.py            # Agent 2: API execution
│   ├── critic.py              # Agent 3: Result validation
│   └── summarizer.py          # Agent 4: Answer generation
│
├── apis/
│   ├── weather_api.py         # Weather data integration
│   ├── news_api.py            # News articles integration
│   └── github_api.py          # GitHub repository data
│
├── database/
│   ├── schema.sql             # SQLite database schema
│   └── db_handler.py          # Database operations
│
├── logs/
│   └── api_calls.db           # SQLite database file
│
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- SQLite3 (usually comes with Python)

### Installation

1. **Clone or navigate to the project directory:**
```bash
cd c:\Users\LENOVO\Desktop\Sem 6\projects\OAS
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
.\venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Initialize the database:**
```bash
python -c "from database.db_handler import DatabaseHandler; db = DatabaseHandler(); db.init_db()"
```

## 📖 Usage

### Starting the Backend Server

```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000`

**API Documentation:** Visit `http://localhost:8000/docs` for interactive API docs

### Starting the Frontend Application

In a new terminal window:

```bash
cd frontend
streamlit run app.py
```

The web interface will open at `http://localhost:8501`

### Making API Requests

Using curl:
```bash
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What'\''s the weather in London?",
    "temperature": 0.7,
    "max_tokens": 1000,
    "api_key": null
  }'
```

Using Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/execute",
    json={
        "query": "What are the latest tech news?",
        "temperature": 0.7,
        "max_tokens": 1000
    }
)

print(response.json())
```

## 🔌 Supported APIs

### Weather API
- Get current weather conditions
- Retrieve temperature, humidity, wind speed
- Support for multiple weather service providers

```python
from apis.weather_api import WeatherAPI

weather = WeatherAPI()
result = weather.call(location="London", api_key="YOUR_API_KEY")
```

### News API
- Search for news articles
- Filter by category and date range
- Get top headlines

```python
from apis.news_api import NewsAPI

news = NewsAPI()
articles = news.call(
    query="artificial intelligence",
    category="technology",
    limit=5
)
```

### GitHub API
- Get repository information
- Search repositories
- Fetch user repositories and issues

```python
from apis.github_api import GitHubAPI

github = GitHubAPI()
repo = github.call(repo_name="torvalds/linux")
```

## 🤖 Agent System

### Agent Workflow

The system processes requests through a pipeline:

```
User Query
    ↓
Planner Agent (Decide APIs)
    ↓
Executor Agent (Call APIs)
    ↓
Critic Agent (Validate Results)
    ↓
Summarizer Agent (Generate Answer)
    ↓
Final Answer
```

### Agent Details

#### Planner Agent
- Analyzes natural language queries
- Identifies required data sources
- Creates an execution plan
- Extracts parameters from user input

#### Executor Agent
- Calls selected APIs
- Handles authentication
- Records API calls
- Implements retry logic

#### Critic Agent
- Validates data completeness
- Checks data relevance
- Evaluates data freshness
- Generates quality scores

#### Summarizer Agent
- Processes validated data
- Formats comprehensive answers
- Handles different data types
- Provides confidence scores

## 📊 Database Schema

The system uses SQLite with the following main tables:

- **executions** - Stores execution records
- **api_calls** - Records all API calls made
- **agent_steps** - Tracks each agent's execution
- **query_history** - Maintains query history
- **performance_metrics** - Stores performance data
- **error_logs** - Records errors and exceptions
- **configuration** - System configuration

## 📈 API Endpoints

### Core Endpoints

- `POST /execute` - Execute multi-agent orchestration
- `GET /health` - Health check
- `GET /` - Root information
- `GET /history` - Get execution history (default: 10 records)
- `GET /stats` - Get execution statistics

### Response Format

```json
{
  "status": "success",
  "final_answer": "...",
  "agent_steps": [...],
  "api_calls": [...],
  "execution_time": 2.5,
  "total_tokens_used": 450
}
```

## ⚙️ Configuration

System settings can be configured in the database:

- `max_execution_time` - Maximum execution time in seconds (default: 300)
- `max_api_calls` - Maximum API calls per execution (default: 10)
- `retry_attempts` - Number of retry attempts (default: 3)
- `cache_ttl` - Cache time to live (default: 3600)
- `log_level` - Logging level (default: INFO)

## 🔐 API Keys

To use real APIs, you need to provide API keys:

1. **Weather API:** Get from [OpenWeatherMap](https://openweathermap.org/api)
2. **News API:** Get from [NewsAPI](https://newsapi.org/)
3. **GitHub API:** Get from [GitHub](https://github.com/settings/tokens)

The system provides mock data when API keys are not provided, making it easy to test without real API credentials.

## 🧪 Testing

Run the test suite:
```bash
# Coming soon
```

Mock data is automatically used for testing when API keys are not provided.

## 📝 Logging

The system logs all operations to:
- Console output (INFO level)
- Database records (all operations)
- Error logs table (errors only)

Configure logging level in the configuration table.

## 🚨 Error Handling

- Automatic retry for failed API calls
- Graceful degradation when APIs fail
- Comprehensive error logging
- User-friendly error messages

## 🎯 Query Examples

### Weather Query
```
"What's the weather in New York?"
"How hot is it in Tokyo right now?"
"Weather forecast for London"
```

### News Query
```
"Show me the latest technology news"
"What are today's business headlines?"
"Find articles about artificial intelligence"
```

### GitHub Query
```
"Tell me about the tensorflow repository"
"What's the status of linux kernel on GitHub?"
"Find popular Python projects"
```

## 📊 Performance Metrics

The system tracks:
- Execution time per request
- API call success rates
- Token usage
- Data quality scores
- Agent performance

Access statistics via:
```bash
curl http://localhost:8000/stats
```

## 🔄 Roadmap

- [ ] Caching layer for API responses
- [ ] Advanced query understanding with transformers
- [ ] Multi-modal response generation
- [ ] Real-time data streaming
- [ ] Advanced analytics dashboard
- [ ] Custom agent creation framework
- [ ] Integration with more APIs
- [ ] Distributed execution support

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 📧 Support

For issues, questions, or suggestions, please create an issue in the repository.

## 👨‍💻 Author

Created as part of Semester 6 projects

## 🙏 Acknowledgments

- OpenWeatherMap for weather data
- NewsAPI for news articles
- GitHub API for repository data
- FastAPI for the backend framework
- Streamlit for the frontend framework

---

**Happy Orchestrating! 🚀**
