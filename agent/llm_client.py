# agent/llm_client.py
import os
import asyncio
from typing import Any
# new client
from openai import OpenAI

class LLMClient:
    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key or os.getenv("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")
        # instantiate new OpenAI client; it will use env var by default
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = OpenAI()  # will read from env if available
        self.model = model

    async def chat(self, system: str, user: str, max_tokens: int = 512) -> str:
        """
        Async wrapper around blocking client.chat.completions.create call.
        Returns the assistant text content.
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._chat_sync, system, user, max_tokens)

    # вставь в agent/llm_client.py, заменяя существующий _chat_sync
    def _chat_sync(self, system: str, user: str, max_tokens: int) -> str:
        # Build messages
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.2,
            )
            try:
                return resp.choices[0].message.get("content", "").strip()
            except Exception:
                return str(resp)
        except Exception as e:
            # Graceful fallback when OpenAI is unavailable (quota, network, etc.)
            err_text = str(e).lower()
            print("[llm_client] OpenAI error:", e)
            # If it's a quota / insufficient_quota error - provide a conservative fallback plan
            if "insufficient_quota" in err_text or "quota" in err_text or "rate limit" in err_text:
                # Simple fallback planner: try to infer a short plan from the user instruction
                # Very small heuristic: if user mentions 'youtube' or 'youtube.com', open it; otherwise perform a google search
                u = user.lower()
                if "youtube" in u or "youtube.com" in u:
                    return "1) Open https://www.youtube.com\n2) Search for the requested term\n3) Click the first relevant video"
                # fallback: search query
                return f"1) Search Google for: {user}\n2) Open the first relevant result\n3) Extract requested info"
            # For other errors, re-raise so dev can see full trace (or fallback to a generic message)
            raise
