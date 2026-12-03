"""Capture reported trace metrics without estimating unavailable fields."""

import re
from typing import Any, Dict

SECRET_KEYS = {
    "authorization",
    "api_key",
    "apikey",
    "token",
    "refresh_token",
    "refreshtoken",
    "secret",
    "password",
    "x-agent-api-key",
}


def redact(value: Any) -> Any:
    """Remove credential fields and URL credential parameters from exported evidence."""
    if isinstance(value, dict):
        return {
            k: ("[REDACTED]" if k.lower() in SECRET_KEYS else redact(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        return re.sub(
            r"(?i)([?&](?:token|refreshToken|api_key)=)[^&\s]+", r"\1[REDACTED]", value
        )
    return value


def summarize_trace(trace: Dict[str, Any]) -> Dict[str, Any]:
    """Keep the original usage shape; missing cost is null, never zero."""
    usage = trace.get("usage")
    total = usage.get("total", {}) if isinstance(usage, dict) else {}
    usd = (
        (usage.get("metered") or {}).get("cost_usd")
        if isinstance(usage, dict)
        else None
    )
    if usd is None and isinstance(total, dict):
        usd = total.get("usd")
    return dict(
        fingerprint=trace.get("fingerprint"),
        engine_build=trace.get("engine_build"),
        runtime_ms=(trace.get("took_ms") or {}).get("total"),
        reported_usd=usd,
        usage=usage,
        model_calls=trace.get("model_calls"),
        wrote=trace.get("wrote", (trace.get("actions") or {}).get("wrote")),
        error=trace.get("error"),
    )


def extract_traces(payload: Any) -> list:
    """Find full turn traces, not their nested program metadata objects."""
    result = []

    def visit(obj):
        if isinstance(obj, dict):
            if "took_ms" in obj and ("meaning" in obj or "program" in obj):
                program = obj.get("program") or {}
                result.append(
                    summarize_trace(
                        dict(
                            obj,
                            **{
                                k: program.get(k)
                                for k in ["fingerprint", "engine_build"]
                            },
                        )
                    )
                )
            else:
                for value in obj.values():
                    visit(value)
        elif isinstance(obj, list):
            for value in obj:
                visit(value)

    visit(payload)
    return result
