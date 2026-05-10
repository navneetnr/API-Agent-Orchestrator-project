"""Shared request/response schemas for all agents.

Design goals:
- Every agent returns predictable JSON structures
- Error handling is structured (no raw exceptions leaking)
- Keep shapes stable so UI/backend/DB can rely on them
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict, Literal
from dataclasses import dataclass


class PlannerOutput(TypedDict, total=False):
    success: bool
    apis: List[str]
    params: Dict[str, Any]
    error: str
    raw: Any


class APIResultSuccess(TypedDict, total=False):
    success: Literal[True]
    data: Dict[str, Any]
    timestamp: str


class APIResultFailure(TypedDict, total=False):
    success: Literal[False]
    error: str


APIResult = Dict[str, Any]


class ExecutorOutput(TypedDict, total=False):
    success: bool
    api_results: Dict[str, APIResult]
    error: str
    api_calls: List[Dict[str, Any]]


class CriticOutput(TypedDict, total=False):
    success: bool
    needs_retry: bool
    validation: Dict[str, Dict[str, Any]]
    error: str


class SummarizerOutput(TypedDict, total=False):
    success: bool
    answer: str
    error: str
    model: str
    timestamp: str
    debug: Dict[str, Any]

