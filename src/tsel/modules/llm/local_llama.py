"""LlmClient for a model server on this computer, over the OpenAI-compatible chat API
(llama-server from "tsel llm start"; Ollama offers the same API).
"""
import http.client
import json
import re
import urllib.error
import urllib.request

from ...ports.llm import LlmError

THINKING = re.compile(r"<think>.*?</think>", re.DOTALL)
MAX_TOKENS = 1024


class LocalLlama:
    name, version = "local_llama", "1"

    def __init__(self, url: str = "http://127.0.0.1:8080", model: str = "", timeout_s: float = 600.0):
        if not url.startswith(("http://", "https://")):
            raise ValueError(f"[llm] url must start with http:// or https://, not {url!r}")
        self.url, self.model, self.timeout_s = url.rstrip("/"), model, timeout_s
        # No proxy: the server is local, and a proxy of the system must not get the code.
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def from_settings(cls, config):
        return cls(config.llm.url, config.llm.model, config.llm.timeout_s)

    def complete(self, prompt: str) -> str:
        body = {"messages": [{"role": "user", "content": prompt}],
                "temperature": 0, "seed": 0, "max_tokens": MAX_TOKENS,
                # Qwen would otherwise think at length before it answers.
                "chat_template_kwargs": {"enable_thinking": False}}
        if self.model:
            body["model"] = self.model
        request = urllib.request.Request(f"{self.url}/v1/chat/completions", json.dumps(body).encode("utf-8"),
                                         {"Content-Type": "application/json"})
        try:
            with self._opener.open(request, timeout=self.timeout_s) as response:
                data = response.read()
        except urllib.error.HTTPError as error:
            why = error.read().decode("utf-8", "replace")[:500]
            raise LlmError(f"{self.url}: HTTP {error.code}: {why}") from error
        except (OSError, http.client.HTTPException) as error:
            raise LlmError(f"{self.url}: no answer ({error}); is the model server running "
                           "(tsel llm start)?") from error
        try:
            text = json.loads(data)["choices"][0]["message"]["content"]
            if not isinstance(text, str):
                raise TypeError("no text")
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise LlmError(f"{self.url}: unexpected response: {data[:500]!r}") from error
        return THINKING.sub("", text).strip()
