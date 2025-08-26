# Location: app/services/classifier.py

import os
import json
import asyncio
from openai import OpenAI
import random

# Initialize OpenAI client with API key from env
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -------------------------
# Text Classification
# -------------------------
async def classify_text(content: str) -> dict:
    """
    Asynchronously classify text using GPT-4.

    Returns:
        dict: {
            classification: str ('toxic'|'spam'|'harassment'|'safe'|'error'),
            confidence: float,
            reasoning: str
        }
    """
    try:
        # Run OpenAI call in a thread-safe manner
        response = await asyncio.to_thread(
            lambda: client.chat.completions.create(
                model="gpt-4o-mini",  # replace with "gpt-4o" if available
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a content moderation classifier. "
                            "Flag harmful, hateful, sexual, violent, or spammy content."
                        )
                    },
                    {"role": "user", "content": content}
                ],
                temperature=0,
                max_tokens=150
            )
        )

        output = response.choices[0].message.content.strip()

        # Attempt to parse JSON output; fallback to simple heuristic
        try:
            parsed = json.loads(output)
        except Exception:
            parsed = {
                "classification": "safe" if "safe" in output.lower() else "flagged",
                "confidence": 0.9,
                "reasoning": output
            }

        return parsed

    except Exception as e:
        return {
            "classification": "error",
            "confidence": 0.0,
            "reasoning": f"Failed to classify text: {e}"
        }


# -------------------------
# Image Classification (Placeholder)
# -------------------------
async def classify_image(image_url: str = None, image_base64: str = None) -> dict:
    """
    Placeholder async image classifier using simple keyword logic.
    Can be replaced with GPT-4V/Gemini Vision calls.

    Returns:
        dict: {
            classification: str ('nsfw'|'safe'),
            confidence: float,
            reasoning: str
        }
    """
    identifier = image_url or image_base64 or ""

    # Simulate async network call
    await asyncio.sleep(0.1)

    if "nsfw" in identifier.lower():
        return {
            "classification": "nsfw",
            "confidence": round(random.uniform(0.80, 0.95), 2),
            "reasoning": "Image identifier contains 'nsfw'."
        }

    return {
        "classification": "safe",
        "confidence": round(random.uniform(0.95, 0.999), 3),
        "reasoning": "No risky keywords detected in image identifier."
    }
