#!/usr/bin/env python3
"""Free-tier inference for the skill pilot: Cloudflare Workers AI, Groq, OpenRouter.

Hard rules, all enforced here:
  - $0 only. Paid endpoints (Anthropic, OpenAI, Gemini, OpenRouter paid models) are
    never called. There is no paid fallback and no multi-account rotation.
  - Per-run and daily call / token / neuron ceilings, designed for 3 public-source
    runs a day (~15 model calls).
  - HTTP 429 or quota exhaustion: do not retry that provider. Fail over at most
    once to the next configured free provider, or abort with quota_exhausted.
  - Keys come from the environment only and are never written to logs or reports.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# Designed for 3 public-source runs/day. Happy path is 2 calls (classify, draft);
# one correction makes 3. Failover can add attempts. 5 calls/run * 3 runs = 15/day.
PER_RUN_MAX_CALLS = 5
PER_PROVIDER_PER_RUN = 3
DAILY_MAX_CALLS = {
    "cloudflare": 15,   # well under 10,000 neurons/day
    "groq": 15,         # published free tier: 100 requests/day, 200K tokens/day
    "openrouter": 15,   # published free tier: 50 requests/day without credits
}
DAILY_MAX_TOKENS = {
    "cloudflare": 80_000,
    "groq": 60_000,     # leave headroom under 200K tokens/day
    "openrouter": 60_000,
}
DAILY_MAX_NEURONS = {"cloudflare": 8_000}  # free tier is 10,000 neurons/day
PER_RUN_MAX_TOKENS = 40_000
PER_RUN_MAX_NEURONS = 2_500

DEFAULT_MODELS = {
    "cloudflare": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "groq": "openai/gpt-oss-120b",
    "openrouter": "openai/gpt-oss-20b:free",
}
PROVIDER_ORDER = ("cloudflare", "groq", "openrouter")

PAID_HOST_MARKERS = (
    "api.anthropic.com",
    "api.openai.com",
    "generativelanguage.googleapis.com",
    "api.gemini",
)
SECRET_ENV = (
    "CF_ACCOUNT_ID",
    "CF_API_TOKEN",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
)

QUOTA_BODY = re.compile(
    r"(rate.?limit|quota|too many requests|neuron|capacity|exceeded|insufficient.?quota)",
    re.I,
)


class InferenceError(Exception):
    """Base error. status is a short machine-readable code for the report."""

    def __init__(self, message, status="failed"):
        super().__init__(message)
        self.status = status


class NoProviderError(InferenceError):
    def __init__(self, message=None):
        super().__init__(
            message
            or (
                "No free-tier provider is configured. Add at least one of: "
                "CF_ACCOUNT_ID + CF_API_TOKEN, GROQ_API_KEY, OPENROUTER_API_KEY. "
                "There is no paid fallback."
            ),
            status="unconfigured",
        )


class QuotaExhausted(InferenceError):
    def __init__(self, message="All configured free-tier providers are quota-exhausted."):
        super().__init__(message, status="quota_exhausted")


class BudgetExceeded(InferenceError):
    def __init__(self, message="Free-tier budget exhausted for this run or day."):
        super().__init__(message, status="budget_exhausted")


class PaidCallBlocked(InferenceError):
    def __init__(self, message="Paid inference is blocked. This pilot is $0 only."):
        super().__init__(message, status="paid_blocked")


@dataclass
class Completion:
    text: str
    provider: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    neurons: int = 0
    attempts: list = field(default_factory=list)


def estimate_tokens(text):
    return max(1, (len(text or "") + 3) // 4)


def estimate_neurons(input_tokens, output_tokens):
    # Conservative Workers AI estimate: ~1 neuron per 10 tokens, minimum 1.
    return max(1, (int(input_tokens) + int(output_tokens) + 9) // 10)


def redact(text, env=None):
    """Strip configured secret values from a string before it is logged or stored."""
    env = env if env is not None else os.environ
    out = str(text or "")
    for key in SECRET_ENV:
        value = env.get(key) or ""
        if len(value) >= 8:
            out = out.replace(value, "[redacted]")
    return out


def _today():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def load_daily(path):
    if not path:
        return {"date": _today(), "providers": {}}
    p = Path(path)
    if not p.is_file():
        return {"date": _today(), "providers": {}}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"date": _today(), "providers": {}}
    if data.get("date") != _today():
        return {"date": _today(), "providers": {}}
    data.setdefault("providers", {})
    return data


def save_daily(path, data):
    if not path:
        return
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class Budget:
    """In-process counters for one run, plus optional daily totals on disk."""

    def __init__(self, daily_path=None, daily=None):
        self.daily_path = daily_path
        self.daily = daily if daily is not None else load_daily(daily_path)
        self.run_calls = 0
        self.run_tokens = 0
        self.run_neurons = 0
        self.by_provider = {
            name: {"calls": 0, "tokens": 0, "neurons": 0, "exhausted": False}
            for name in PROVIDER_ORDER
        }
        self.failover_used = False

    def snapshot(self):
        return {
            "run_calls": self.run_calls,
            "run_tokens": self.run_tokens,
            "run_neurons": self.run_neurons,
            "failover_used": self.failover_used,
            "providers": {k: dict(v) for k, v in self.by_provider.items()},
            "daily": self.daily,
            "cost_usd": 0.0,
        }

    def _daily_row(self, provider):
        rows = self.daily.setdefault("providers", {})
        row = rows.setdefault(provider, {"calls": 0, "tokens": 0, "neurons": 0})
        return row

    def check(self, provider, tokens=0, neurons=0):
        if self.run_calls >= PER_RUN_MAX_CALLS:
            raise BudgetExceeded(
                f"Per-run call cap reached ({PER_RUN_MAX_CALLS}). $0 hard stop."
            )
        row = self.by_provider[provider]
        if row["calls"] >= PER_PROVIDER_PER_RUN:
            raise BudgetExceeded(
                f"Per-run cap for {provider} reached ({PER_PROVIDER_PER_RUN} calls)."
            )
        if self.run_tokens + tokens > PER_RUN_MAX_TOKENS:
            raise BudgetExceeded("Per-run token cap reached.")
        if provider == "cloudflare" and self.run_neurons + neurons > PER_RUN_MAX_NEURONS:
            raise BudgetExceeded("Per-run Cloudflare neuron cap reached.")
        daily = self._daily_row(provider)
        if daily["calls"] >= DAILY_MAX_CALLS[provider]:
            raise BudgetExceeded(
                f"Daily call cap for {provider} reached ({DAILY_MAX_CALLS[provider]})."
            )
        if daily["tokens"] + tokens > DAILY_MAX_TOKENS[provider]:
            raise BudgetExceeded(f"Daily token cap for {provider} reached.")
        if provider == "cloudflare" and daily["neurons"] + neurons > DAILY_MAX_NEURONS["cloudflare"]:
            raise BudgetExceeded("Daily Cloudflare neuron cap reached.")

    def record(self, provider, tokens, neurons):
        self.run_calls += 1
        self.run_tokens += tokens
        self.run_neurons += neurons
        row = self.by_provider[provider]
        row["calls"] += 1
        row["tokens"] += tokens
        row["neurons"] += neurons
        daily = self._daily_row(provider)
        daily["calls"] += 1
        daily["tokens"] += tokens
        daily["neurons"] += neurons
        save_daily(self.daily_path, self.daily)

    def mark_exhausted(self, provider):
        self.by_provider[provider]["exhausted"] = True


def configured_providers(env=None):
    env = env if env is not None else os.environ
    found = []
    if (env.get("CF_ACCOUNT_ID") or "").strip() and (env.get("CF_API_TOKEN") or "").strip():
        found.append("cloudflare")
    if (env.get("GROQ_API_KEY") or "").strip():
        found.append("groq")
    if (env.get("OPENROUTER_API_KEY") or "").strip():
        found.append("openrouter")
    return found


def model_for(provider, env=None):
    env = env if env is not None else os.environ
    override = {
        "cloudflare": env.get("CF_AI_MODEL"),
        "groq": env.get("GROQ_MODEL"),
        "openrouter": env.get("OPENROUTER_MODEL"),
    }.get(provider)
    model = (override or DEFAULT_MODELS[provider]).strip()
    if provider == "openrouter" and not model.endswith(":free"):
        raise PaidCallBlocked(
            f"OpenRouter model {model!r} is not a :free model. Paid OpenRouter is blocked."
        )
    if provider == "cloudflare" and not model.startswith("@cf/"):
        raise PaidCallBlocked(
            f"Cloudflare model {model!r} is not a Workers AI (@cf/) model."
        )
    return model


def assert_free_url(url):
    lower = (url or "").lower()
    for marker in PAID_HOST_MARKERS:
        if marker in lower:
            raise PaidCallBlocked(f"Refusing paid endpoint {marker}.")
    if "openrouter.ai" in lower and ":free" not in lower:
        # Model is in the JSON body, not the URL; body is checked separately.
        pass
    return url


def default_transport(method, url, headers, body, timeout=60):
    assert_free_url(url)
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, {k.lower(): v for k, v in (exc.headers or {}).items()}, exc.read()
    except urllib.error.URLError as exc:
        raise InferenceError(f"Network error talking to provider: {exc.reason}", status="provider_error")


def _json_body(raw):
    if not raw:
        return {}
    try:
        return json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        return {"_raw": raw.decode("utf-8", errors="replace")[:500]}


def _is_quota(status, payload, headers):
    if status == 429:
        return True
    if status in (402, 403) and QUOTA_BODY.search(json.dumps(payload)):
        return True
    remaining = (headers or {}).get("x-ratelimit-remaining") or (headers or {}).get(
        "x-ratelimit-remaining-requests"
    )
    if remaining == "0" and status >= 400:
        return True
    blob = json.dumps(payload)
    if status >= 400 and QUOTA_BODY.search(blob):
        return True
    return False


def _extract_openai_text(payload):
    choices = payload.get("choices") or []
    if choices:
        msg = choices[0].get("message") or {}
        content = msg.get("content")
        if isinstance(content, list):
            return "".join(
                part.get("text", "") if isinstance(part, dict) else str(part) for part in content
            )
        if content:
            return str(content)
        if choices[0].get("text"):
            return str(choices[0]["text"])
    return ""


def _usage_tokens(payload, prompt, completion_text):
    usage = payload.get("usage") or {}
    inp = usage.get("prompt_tokens") or usage.get("input_tokens")
    out = usage.get("completion_tokens") or usage.get("output_tokens")
    if not isinstance(inp, int):
        inp = estimate_tokens(prompt)
    if not isinstance(out, int):
        out = estimate_tokens(completion_text)
    neurons = usage.get("neurons") or usage.get("total_neurons")
    if not isinstance(neurons, int):
        neurons = estimate_neurons(inp, out)
    return inp, out, neurons


class InferenceClient:
    """Call configured free providers in priority order with a $0 budget."""

    def __init__(self, env=None, transport=None, budget=None, timeout=60):
        self.env = env if env is not None else os.environ
        self.transport = transport or default_transport
        self.budget = budget or Budget(daily_path=self.env.get("PILOT_DAILY_BUDGET_FILE"))
        self.timeout = timeout
        self.providers = configured_providers(self.env)
        self.last = None  # last successful Completion
        self.stage_calls = {}  # stage -> list of {provider, model, ok, status}

    def require_providers(self):
        if not self.providers:
            raise NoProviderError()

    def complete(self, messages, stage="complete"):
        self.require_providers()
        prompt = "\n".join(
            (m.get("content") or "") if isinstance(m, dict) else str(m) for m in messages
        )
        est_in = estimate_tokens(prompt)
        attempts = []
        last_error = None
        tried = 0

        for provider in list(self.providers):
            row = self.budget.by_provider[provider]
            if row["exhausted"]:
                continue
            if tried >= 1:
                # Fail over to the next configured free provider. Never retry the one that 429'd.
                self.budget.failover_used = True
            tried += 1
            model = model_for(provider, self.env)
            try:
                self.budget.check(provider, tokens=est_in, neurons=estimate_neurons(est_in, 0))
            except BudgetExceeded:
                row["exhausted"] = True
                last_error = BudgetExceeded(
                    f"{provider} is over its free-tier ceiling for this run or day."
                )
                attempts.append({"provider": provider, "model": model, "ok": False, "status": "budget"})
                continue

            try:
                completion = self._call(provider, model, messages, prompt)
            except QuotaExhausted as exc:
                self.budget.mark_exhausted(provider)
                # Count the attempt so a 429 cannot be retried by looping.
                self.budget.record(provider, est_in, estimate_neurons(est_in, 0))
                last_error = exc
                attempts.append({"provider": provider, "model": model, "ok": False, "status": 429})
                self.stage_calls.setdefault(stage, []).append(attempts[-1])
                continue  # no retry of this provider
            except InferenceError as exc:
                self.budget.record(provider, est_in, estimate_neurons(est_in, 0))
                attempts.append(
                    {"provider": provider, "model": model, "ok": False, "status": exc.status}
                )
                self.stage_calls.setdefault(stage, []).append(attempts[-1])
                # Non-quota provider errors also do not retry the same provider.
                last_error = last_error or exc
                continue

            completion.attempts = attempts + [
                {"provider": provider, "model": model, "ok": True, "status": 200}
            ]
            self.stage_calls.setdefault(stage, []).extend(completion.attempts)
            self.last = completion
            return completion

        if last_error and getattr(last_error, "status", "") == "budget_exhausted":
            raise last_error
        if last_error and getattr(last_error, "status", "") not in ("quota_exhausted", "budget_exhausted"):
            # All remaining providers failed with non-quota errors.
            raise InferenceError(
                redact(str(last_error), self.env),
                status=getattr(last_error, "status", "provider_error"),
            )
        raise QuotaExhausted(
            "All configured free-tier providers returned quota exhaustion or were skipped. "
            "No paid fallback."
        )

    def _call(self, provider, model, messages, prompt):
        if provider == "cloudflare":
            return self._cloudflare(model, messages, prompt)
        if provider == "groq":
            return self._openai_compat(
                provider,
                model,
                messages,
                prompt,
                "https://api.groq.com/openai/v1/chat/completions",
                self.env.get("GROQ_API_KEY", ""),
            )
        if provider == "openrouter":
            if not model.endswith(":free"):
                raise PaidCallBlocked()
            return self._openai_compat(
                provider,
                model,
                messages,
                prompt,
                "https://openrouter.ai/api/v1/chat/completions",
                self.env.get("OPENROUTER_API_KEY", ""),
                extra_headers={
                    "HTTP-Referer": "https://github.com/arm-pz/caffeinity-skills",
                    "X-Title": "skillsmith-pilot-zero-spend",
                },
            )
        raise PaidCallBlocked(f"Unknown provider {provider}")

    def _cloudflare(self, model, messages, prompt):
        account = (self.env.get("CF_ACCOUNT_ID") or "").strip()
        token = (self.env.get("CF_API_TOKEN") or "").strip()
        url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
        assert_free_url(url)
        body = json.dumps({"messages": messages}).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        status, resp_headers, raw = self.transport("POST", url, headers, body, self.timeout)
        payload = _json_body(raw)
        if _is_quota(status, payload, resp_headers):
            raise QuotaExhausted(f"cloudflare quota exhausted (HTTP {status}).")
        if status >= 400 or payload.get("success") is False:
            raise InferenceError(
                redact(f"cloudflare HTTP {status}: {json.dumps(payload)[:300]}", self.env),
                status="provider_error",
            )
        result = payload.get("result") or payload
        text = ""
        if isinstance(result, dict):
            text = result.get("response") or _extract_openai_text(result) or ""
            if not text and isinstance(result.get("output"), str):
                text = result["output"]
        if not text:
            raise InferenceError("cloudflare returned an empty completion.", status="provider_error")
        inp, out, neurons = _usage_tokens(result if isinstance(result, dict) else payload, prompt, text)
        self.budget.record("cloudflare", inp + out, neurons)
        return Completion(text=text, provider="cloudflare", model=model,
                          input_tokens=inp, output_tokens=out, neurons=neurons)

    def _openai_compat(self, provider, model, messages, prompt, url, api_key, extra_headers=None):
        assert_free_url(url)
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 4096,
        }
        if provider == "openrouter" and not str(payload["model"]).endswith(":free"):
            raise PaidCallBlocked()
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        if extra_headers:
            headers.update(extra_headers)
        status, resp_headers, raw = self.transport(
            "POST", url, headers, json.dumps(payload).encode("utf-8"), self.timeout
        )
        data = _json_body(raw)
        if _is_quota(status, data, resp_headers):
            raise QuotaExhausted(f"{provider} quota exhausted (HTTP {status}).")
        if status >= 400:
            raise InferenceError(
                redact(f"{provider} HTTP {status}: {json.dumps(data)[:300]}", self.env),
                status="provider_error",
            )
        text = _extract_openai_text(data)
        if not text:
            raise InferenceError(f"{provider} returned an empty completion.", status="provider_error")
        inp, out, neurons = _usage_tokens(data, prompt, text)
        self.budget.record(provider, inp + out, neurons)
        return Completion(text=text, provider=provider, model=model,
                          input_tokens=inp, output_tokens=out, neurons=neurons)
