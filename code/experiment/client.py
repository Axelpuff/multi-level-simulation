"""OpenRouter client, budget guard, and the one-action-per-call wrapper (Sections 2 and 6)."""

import asyncio
import hashlib
import json
import os
import random
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import config
from .games import parse_action


class BudgetExceeded(RuntimeError):
    pass


class ApiError(RuntimeError):
    pass


@dataclass
class Completion:
    text: str | None
    model: str | None
    provider: str | None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    cost_usd: float = 0.0
    latency_s: float = 0.0
    finish_reason: str | None = None


def load_api_key() -> str | None:
    """OPENROUTER_API_KEY from the environment, else from a KEY=VALUE line in the repo's .env."""
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"]
    env = config.REPO / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip().removeprefix("export ").strip()
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip("'\"") or None
    return None


def estimate_cost(slug: str, prompt_tokens: int, completion_tokens: int) -> float:
    pin, pout = config.PRICES.get(slug, config.FALLBACK_PRICE)
    return (prompt_tokens * pin + completion_tokens * pout) / 1e6


class OpenRouterClient:
    """Async chat-completions client. HTTP 429, 5xx, timeouts and in-body errors are retried
    with exponential backoff (Section 6); these retries do not count as parse attempts."""

    def __init__(self, slug: str, api_key: str | None = None, extra_body: dict | None = None):
        import httpx  # imported here so tests and analysis run without it

        self.slug = slug
        self.extra_body = config.MODEL_EXTRA_BODY.get(slug, {}) if extra_body is None else extra_body
        key = api_key or load_api_key()
        if not key:
            raise SystemExit("Set OPENROUTER_API_KEY in the environment or in the repo's .env "
                             "to call OpenRouter.")
        self._httpx = httpx
        self._client = httpx.AsyncClient(
            timeout=config.REQUEST_TIMEOUT_S,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                     "X-Title": "multi-level-simulation experiment"},
        )
        self.url = os.environ.get("OPENROUTER_URL", config.OPENROUTER_URL)

    async def aclose(self):
        await self._client.aclose()

    def _body(self, user_prompt: str) -> dict:
        return {
            "model": self.slug,
            "messages": [
                {"role": "system", "content": config.SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": config.TEMPERATURE,
            "max_tokens": config.MAX_TOKENS,
            "usage": {"include": True},
            **self.extra_body,
        }

    def settings(self) -> dict:
        """The request settings shared by every call, for the data record."""
        body = self._body("")
        body.pop("messages")
        return {**body, "system_prompt": config.SYSTEM_PROMPT}

    async def complete(self, user_prompt: str) -> Completion:
        delay = config.HTTP_BACKOFF_START_S
        last_err = None
        for attempt in range(config.HTTP_RETRIES + 1):
            t0 = time.monotonic()
            try:
                resp = await self._client.post(self.url, json=self._body(user_prompt))
                latency = time.monotonic() - t0
                if resp.status_code == 429 or resp.status_code >= 500:
                    last_err = f"HTTP {resp.status_code}: {resp.text[:300]}"
                elif resp.status_code >= 400:
                    raise ApiError(f"HTTP {resp.status_code}: {resp.text[:500]}")
                else:
                    data = resp.json()
                    if "error" in data and not data.get("choices"):
                        last_err = f"error in body: {str(data['error'])[:300]}"
                    else:
                        return self._parse(data, latency)
            except (self._httpx.TimeoutException, self._httpx.TransportError) as e:
                last_err = f"{type(e).__name__}: {e}"
            if attempt < config.HTTP_RETRIES:
                await asyncio.sleep(delay * (1 + 0.25 * random.random()))
                delay *= 2
        raise ApiError(f"gave up after {config.HTTP_RETRIES} retries: {last_err}")

    def _parse(self, data: dict, latency: float) -> Completion:
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        usage = data.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        pt = int(usage.get("prompt_tokens") or 0)
        ct = int(usage.get("completion_tokens") or 0)
        cost = usage.get("cost")
        if cost is None:
            cost = estimate_cost(self.slug, pt, ct)
        return Completion(
            text=msg.get("content"),
            model=data.get("model"),
            provider=data.get("provider"),
            prompt_tokens=pt,
            completion_tokens=ct,
            reasoning_tokens=int(details.get("reasoning_tokens") or 0),
            cost_usd=float(cost),
            latency_s=latency,
            finish_reason=choice.get("finish_reason"),
        )


def prompt_sha256(user_prompt: str) -> str:
    return hashlib.sha256((config.SYSTEM_PROMPT + "\n\n" + user_prompt).encode()).hexdigest()


@dataclass
class Caller:
    """Wraps a client with the concurrency limit, the budget guard, an API log of every
    response (including unparseable ones), and up to PARSE_ATTEMPTS samples per action."""

    client: object
    slug: str
    data_dir: Path
    budget_usd: float
    concurrency: int = config.CONCURRENCY
    spent_usd: float = 0.0
    _sem: asyncio.Semaphore = field(init=False)

    def __post_init__(self):
        self._sem = asyncio.Semaphore(self.concurrency)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.api_log = self.data_dir / "api_log.jsonl"
        if self.api_log.exists():
            with self.api_log.open() as f:
                self.spent_usd = sum(json.loads(line).get("cost_usd", 0.0) for line in f if line.strip())

    def _check_budget(self):
        if self.spent_usd >= self.budget_usd:
            raise BudgetExceeded(
                f"{self.slug}: spent ${self.spent_usd:.2f}, cap ${self.budget_usd:.2f}")

    async def action(self, game: str, user_prompt: str, tag: dict) -> dict | None:
        """Return a call record (Section 7 fields) or None if every attempt failed to parse."""
        failed = []
        cost = 0.0
        pt = ct = rt = 0
        latency = 0.0
        for attempt in range(1, config.PARSE_ATTEMPTS + 1):
            self._check_budget()
            async with self._sem:
                self._check_budget()
                comp: Completion = await self.client.complete(user_prompt)
            self.spent_usd += comp.cost_usd
            cost += comp.cost_usd
            pt += comp.prompt_tokens
            ct += comp.completion_tokens
            rt += comp.reasoning_tokens
            latency += comp.latency_s
            act = parse_action(comp.text, game)
            with self.api_log.open("a") as f:
                f.write(json.dumps({**tag, "attempt": attempt, "parsed": act is not None,
                                    "finish_reason": comp.finish_reason,
                                    "completion_tokens": comp.completion_tokens,
                                    "reasoning_tokens": comp.reasoning_tokens,
                                    "cost_usd": comp.cost_usd, "model_returned": comp.model,
                                    "provider": comp.provider, "ts": time.time(),
                                    # keep the text of failed replies, which no call record holds
                                    "text": None if act is not None else comp.text}) + "\n")
            if act is not None:
                return {
                    "provider": comp.provider,
                    "model_returned": comp.model,
                    "prompt_sha256": prompt_sha256(user_prompt),
                    "prompt": user_prompt,
                    "raw_response": comp.text,
                    "action": act,
                    "parse_attempts": attempt,
                    "failed_responses": failed,
                    "prompt_tokens": pt,
                    "completion_tokens": ct,
                    "reasoning_tokens": rt,
                    "cost_usd": cost,
                    "latency_s": round(latency, 3),
                    "finish_reason": comp.finish_reason,
                    "timestamp": time.time(),
                }
            failed.append(comp.text)
        return None
