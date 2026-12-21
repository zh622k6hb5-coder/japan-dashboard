"""Claude API 呼び出しの共通部分（JSON で答えさせる）。

認証: 手元では `ant auth login`（または ANTHROPIC_API_KEY）、
GitHub Actions ではシークレット ANTHROPIC_API_KEY を使います。
"""

from __future__ import annotations

import json
import os

import anthropic

MODEL = os.environ.get("JPDASH_MODEL", "claude-opus-5-5")

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


class ClaudeRefused(RuntimeError):
    pass


def ask_json(system: str, user: str, schema: dict, effort: str = "medium", max_tokens: int = 16000) -> dict:
    """system / user を渡し、schema に沿った JSON を dict で返す。"""
    resp = client().beta.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # 安全判定で断られたときは別モデルで再実行
        thinking={"type": "adaptive"},
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        # system は毎回同じなのでキャッシュして費用を抑える
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
    )
    if resp.stop_reason == "refusal":
        raise ClaudeRefused(getattr(resp.stop_details, "explanation", None) or "refused")
    if resp.stop_reason == "max_tokens":
        raise RuntimeError("出力が max_tokens で途切れました")
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text)
