# Location: app/utils/llm.py
"""
LLM-backed text moderation with OpenAI (fallback to keywords).
"""

import os
from typing import Dict

# --- Fallback keyword classifier ---
SPAM_KEYWORDS = {"buy now", "click here", "free", "subscribe"}
TOXIC_WORDS = {"idiot", "stupid", "hate", "dumb", "loser", "moron"}

def _fallback_classify(text: str) -> Dict[str, str | float]:
    t = text.lower().strip()
    if any(k in t for k in SPAM_KEYWORDS):
        return {"classification": "spam", "confidence": 0.92, "reasoning": "Contains common spam-related phrases"}
    if any(w in t for w in TOXIC_WORDS):
        return {"classification": "toxic", "confidence": 0.95, "reasoning": "Contains insulting or harmful words"}
    return {"classification": "safe", "confidence": 0.99, "reasoning": "No risky keywords detected"}

# --- OpenAI GPT-4 classifier ---
def classify_text(text: str) -> Dict[str, str | float]:
    """
    Returns: { classification: 'toxic'|'spam'|'harassment'|'safe', confidence: float, reasoning: str }
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _fallback_classify(text)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        # Lightweight prompt for categorical moderation
        prompt = (
            "You are a content moderator. Classify the USER text into exactly one of: "
            "'toxic', 'spam', 'harassment', 'safe'. Also estimate a confidence 0.0-1.0 and give a one-line reason.\n"
            "Return STRICT JSON with keys: classification, confidence, reasoning. No extra text.\n"
            f"USER: {text}"
        )

        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )

        raw = resp.choices[0].message.content.strip()
        # Be defensive if the model wraps JSON in code fences
        raw = raw.strip("`").replace("json\n", "").replace("json", "")
        import json as _json
        data = _json.loads(raw)

        # Normalize / clamp
        c = data.get("classification", "safe").lower()
        if c not in {"toxic", "spam", "harassment", "safe"}:
            c = "safe"
        conf = float(data.get("confidence", 0.9))
        conf = max(0.0, min(1.0, conf))
        reason = str(data.get("reasoning", ""))[:500]

        return {"classification": c, "confidence": conf, "reasoning": reason}

    except Exception:
        # Any issue -> fall back
        return _fallback_classify(text)
