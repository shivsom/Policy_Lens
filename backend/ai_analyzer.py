
from __future__ import annotations
import os
import requests
from typing import Dict
import json
import re


def get_model_name():
    return os.getenv("GEMINI_MODEL", "gemini-1.5-flash")


def analyze_policy(policy_text: str) -> Dict:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = get_model_name()

    url = f"https://generativelanguage.googleapis.com/v1/models/{model_name}:generateContent"

    #if not policy_text:
    #    return heuristic_analysis(policy_text)

    if not api_key:
        print("Gemini key missing → using heuristic")
        return heuristic_analysis(policy_text)

    prompt = f"""
You are a privacy policy analyzer.

Return ONLY valid JSON with this schema:

{{
"data_collected": [],
"data_shared_with": [],
"summary": "",
"reasons": [],
"base_privacy_score": 1-10
}}

Analyze this privacy policy:

{policy_text[:12000]}
"""

    try:
        r = requests.post(
            f"{url}?key={api_key}",
            json={
                "contents": [
                    {
                        "parts": [{"text": prompt}]
                    }
                ]
            },
            timeout=30
        )
        print("Gemini status:", r.status_code)
        print("Gemini raw response:", r.text[:500])
        if r.status_code != 200:
            print("Gemini API error:", r.status_code, r.text)
            return heuristic_analysis(policy_text)
        
        data = r.json()

        text = data["candidates"][0]["content"]["parts"][0]["text"]

        print("Gemini raw response:", text[:200])

        # Extract JSON from Gemini response
        match = re.search(r"\{.*\}", text, re.DOTALL)

        if match:
            parsed = json.loads(match.group())
            print("Gemini parsed successfully")
            return parsed

        else:
            print("Gemini JSON not found → fallback")
            return heuristic_analysis(policy_text)

    except Exception as e:
        print("Gemini error:", e)
        return heuristic_analysis(policy_text)
   

def heuristic_analysis(text: str):
    lower = text.lower()
    score = 7
    reasons = []
    collected = []
    shared = []

    if "cookie" in lower:
        collected.append("cookies")
    if "location" in lower:
        collected.append("location data")
    if "advertising" in lower:
        shared.append("advertising partners")
        score -= 2
        reasons.append("Advertising partners may receive user data.")
    if "analytics" in lower:
        shared.append("analytics providers")
        score -= 1
        reasons.append("Analytics tracking detected.")

    return {
        "data_collected": collected or ["not clearly specified"],
        "data_shared_with": shared,
        "retention": "unknown",
        "advertising_involved": "advertising" in lower,
        "summary": "Heuristic privacy analysis completed.",
        "reasons": reasons,
        "base_privacy_score": max(1, min(10, score))
    }
