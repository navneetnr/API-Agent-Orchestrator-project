"""
GitHub API Wrapper
Handles GitHub repository information retrieval
"""

import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class GitHubAPI:
    """
    GitHub API wrapper for fetching repository information
    """
    
    def __init__(self):
        self.base_url = "https://api.github.com"
        self.timeout = 10
    
    def call(
        self,
        repo_name: str,
        api_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get GitHub repository information
        
        Args:
            repo_name: Repository name (owner/repo format)
            api_key: Optional GitHub API token
        
        Returns:
            Repository information dictionary
        """
        logger.info(f"Fetching GitHub repository: {repo_name}")
        
        if not repo_name or "/" not in repo_name:
            logger.warning(f"Invalid repo format: {repo_name}")
            return self._get_mock_repo(repo_name)
        
        try:
            return self._call_github_api(repo_name, api_key)
        
        except requests.exceptions.RequestException as e:
            logger.error(f"GitHub API error: {str(e)}")
            return self._get_mock_repo(repo_name)
        except Exception as e:
            logger.error(f"Unexpected error fetching GitHub data: {str(e)}")
            return {
                "error": str(e),
                "repo": repo_name,
                "status": "failed"
            }
    
    def _call_github_api(self, repo_name: str, api_key: Optional[str]) -> Dict[str, Any]:
        """Call GitHub API"""
        headers = {}
        if api_key:
            headers["Authorization"] = f"token {api_key}"
        
        url = f"{self.base_url}/repos/{repo_name}"
        
        response = requests.get(
            url,
            headers=headers,
            timeout=self.timeout
        )
        response.raise_for_status()
        
        data = response.json()
        
        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "url": data.get("html_url"),
            "stars": data.get("stargazers_count"),
            "forks": data.get("forks_count"),
            "watchers": data.get("watchers_count"),
            "language": data.get("language"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "topics": data.get("topics", []),
            "license": data.get("license", {}).get("name"),
            "open_issues": data.get("open_issues_count"),
            "status": "success"
        }
    
    def _get_mock_repo(self, repo_name: str) -> Dict[str, Any]:
        """
        Return mock GitHub repository data
        
        Args:
            repo_name: Repository name
        
        Returns:
            Mock repository dictionary
        """
        import random
        
        return {
            "name": repo_name.split("/")[-1] if "/" in repo_name else repo_name,
            "full_name": repo_name,
            "description": f"Mock repository for {repo_name}",
            "url": f"https://github.com/{repo_name}",
            "stars": random.randint(100, 50000),
            "forks": random.randint(10, 5000),
            "watchers": random.randint(50, 10000),
            "language": random.choice(["Python", "JavaScript", "Java", "C++", "Go"]),
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": datetime.now().isoformat(),
            "topics": ["mock", "sample", "test"],
            "license": "MIT",
            "open_issues": random.randint(0, 100),
            "status": "success (mock)"
        }
    
    def get_user_repos(self, username: str, api_key: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all repositories for a user
        
        Args:
            username: GitHub username
            api_key: Optional GitHub API token
        
        Returns:
            List of repositories
        """
        logger.info(f"Fetching repositories for user: {username}")
        
        try:
            headers = {}
            if api_key:
                headers["Authorization"] = f"token {api_key}"
            
            url = f"{self.base_url}/users/{username}/repos"
            response = requests.get(
                url,
                headers=headers,
                params={"per_page": 30, "sort": "stars"},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            repos = []
            for repo in response.json():
                repos.append({
                    "name": repo.get("name"),
                    "url": repo.get("html_url"),
                    "stars": repo.get("stargazers_count"),
                    "language": repo.get("language"),
                    "description": repo.get("description")
                })
            
            return repos
        
        except Exception as e:
            logger.error(f"Error fetching user repos: {str(e)}")
            return []
    
    def search_repositories(
        self,
        query: str,
        language: Optional[str] = None,
        api_key: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for repositories
        
        Args:
            query: Search query
            language: Filter by programming language
            api_key: Optional API key
            limit: Maximum results
        
        Returns:
            List of matching repositories
        """
        logger.info(f"Searching repositories for: {query}")
        
        try:
            headers = {}
            if api_key:
                headers["Authorization"] = f"token {api_key}"
            
            search_query = query
            if language:
                search_query += f" language:{language}"
            
            params = {
                "q": search_query,
                "sort": "stars",
                "order": "desc",
                "per_page": min(limit, 30)
            }
            
            response = requests.get(
                f"{self.base_url}/search/repositories",
                headers=headers,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            repos = []
            for repo in response.json().get("items", []):
                repos.append({
                    "name": repo.get("name"),
                    "full_name": repo.get("full_name"),
                    "url": repo.get("html_url"),
                    "stars": repo.get("stargazers_count"),
                    "language": repo.get("language"),
                    "description": repo.get("description")
                })
            
            return repos
        
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return []
    
    def get_repo_issues(
        self,
        repo_name: str,
        state: str = "open",
        api_key: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get issues for a repository
        
        Args:
            repo_name: Repository name (owner/repo)
            state: Issue state (open, closed, all)
            api_key: Optional API key
        
        Returns:
            List of issues
        """
        logger.info(f"Fetching {state} issues for {repo_name}")
        
        try:
            headers = {}
            if api_key:
                headers["Authorization"] = f"token {api_key}"
            
            url = f"{self.base_url}/repos/{repo_name}/issues"
            response = requests.get(
                url,
                headers=headers,
                params={"state": state, "per_page": 30},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            issues = []
            for issue in response.json():
                issues.append({
                    "title": issue.get("title"),
                    "number": issue.get("number"),
                    "state": issue.get("state"),
                    "created_at": issue.get("created_at"),
                    "url": issue.get("html_url"),
                    "labels": [label.get("name") for label in issue.get("labels", [])]
                })
            
            return issues
        
        except Exception as e:
            logger.error(f"Error fetching issues: {str(e)}")
            return []
