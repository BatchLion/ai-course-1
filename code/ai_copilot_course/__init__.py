"""Offline-first teaching toolkit for the 20-week AI Copilot course."""

from .llm import LLMClient, MockLLMClient, StructuredReply
from .observability import JsonlLogger, TraceContext

__all__ = [
    "JsonlLogger",
    "LLMClient",
    "MockLLMClient",
    "StructuredReply",
    "TraceContext",
]

__version__ = "1.0.0"
