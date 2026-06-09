"""
AI-powered natural language to SQL converter.
Supports OpenAI, Anthropic, Ollama, and other LLM providers.
"""

import json
import os
from typing import Any, Dict, List, Optional


class LLMProvider:
    """Base LLM provider interface."""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = model or os.environ.get("DBPILOT_MODEL", "gpt-4o-mini")

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.1, max_tokens: int = 2048) -> str:
        """Send chat messages to the LLM and return the response."""
        raise NotImplementedError("Subclasses must implement chat()")


class OpenAIProvider(LLMProvider):
    """OpenAI-compatible API provider (works with OpenAI, Azure, and compatible APIs)."""

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.1, max_tokens: int = 2048) -> str:
        """Send chat completion request using urllib (zero external deps)."""
        import urllib.request
        import urllib.error

        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"LLM API error (HTTP {e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"LLM connection error: {e.reason}")


class AnthropicProvider(LLMProvider):
    """Anthropic Claude API provider."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        super().__init__(api_key=api_key, model=model)
        self.api_key = self.api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
        self.model = self.model or os.environ.get("DBPILOT_MODEL", "claude-sonnet-4-20250514")

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.1, max_tokens: int = 2048) -> str:
        """Send messages to Anthropic Claude API."""
        import urllib.request
        import urllib.error

        url = f"{self.base_url.rstrip('/')}/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        # Convert messages format for Anthropic
        system_msg = ""
        chat_msgs = []
        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            else:
                chat_msgs.append(msg)

        payload = {
            "model": self.model,
            "system": system_msg,
            "messages": chat_msgs,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["content"][0]["text"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Anthropic API error (HTTP {e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"Anthropic connection error: {e.reason}")


class OllamaProvider(LLMProvider):
    """Ollama local LLM provider."""

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        super().__init__(api_key="", base_url=base_url, model=model)
        self.base_url = self.base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = self.model or os.environ.get("DBPILOT_MODEL", "qwen2.5-coder:7b")

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.1, max_tokens: int = 2048) -> str:
        """Send chat request to local Ollama instance."""
        import urllib.request
        import urllib.error

        url = f"{self.base_url.rstrip('/')}/api/chat"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["message"]["content"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Ollama API error (HTTP {e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"Ollama connection error: {e.reason}. Is Ollama running?")


def get_provider(provider_name: str = "openai", **kwargs) -> LLMProvider:
    """Factory function to create an LLM provider instance."""
    providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "ollama": OllamaProvider,
    }
    if provider_name not in providers:
        raise ValueError(f"Unknown provider '{provider_name}'. Available: {list(providers.keys())}")
    return providers[provider_name](**kwargs)


# ─── SQL Generation Prompts ───────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert database assistant. Your task is to convert natural language questions into accurate SQL queries.

Rules:
1. Only output the SQL query, nothing else. No explanations, no markdown formatting.
2. Use the exact table and column names from the schema provided.
3. Optimize queries for readability and performance.
4. Handle edge cases (NULL values, empty tables, etc.) gracefully.
5. For aggregation queries, use appropriate GROUP BY clauses.
6. Always use proper WHERE clauses for filtering.
7. If the question is ambiguous, make reasonable assumptions based on the schema.
8. For SQLite, use SQLite-compatible syntax. For PostgreSQL, use PostgreSQL syntax. For MySQL, use MySQL syntax.
"""

ANALYSIS_PROMPT = """You are a data analysis assistant. Analyze the SQL query results and provide a concise, insightful summary.

Rules:
1. Provide a clear summary of the data patterns and insights.
2. Highlight notable values, trends, or anomalies.
3. Keep the response concise (3-5 sentences max).
4. Use plain language that non-technical users can understand.
5. Include specific numbers and values from the data.
"""


class SQLGenerator:
    """Converts natural language to SQL using LLM."""

    def __init__(self, provider: LLMProvider):
        self.provider = provider

    def generate_sql(
        self,
        question: str,
        schema_context: str,
        db_type: str = "sqlite",
    ) -> str:
        """Generate SQL from natural language question."""
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Database type: {db_type}\n\n"
                    f"Database schema:\n{schema_context}\n\n"
                    f"Question: {question}\n\n"
                    f"SQL query:"
                ),
            },
        ]
        response = self.provider.chat(messages)
        # Clean up response - extract SQL if wrapped in markdown
        sql = response.strip()
        if sql.startswith("```"):
            lines = sql.split("\n")
            # Remove first and last lines (markdown fences)
            sql = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        return sql.strip().rstrip(";")

    def analyze_results(
        self,
        question: str,
        sql: str,
        result_summary: str,
    ) -> str:
        """Analyze query results and provide insights."""
        messages = [
            {"role": "system", "content": ANALYSIS_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Original question: {question}\n"
                    f"SQL query executed: {sql}\n"
                    f"Query results:\n{result_summary}\n\n"
                    f"Analysis:"
                ),
            },
        ]
        return self.provider.chat(messages)
