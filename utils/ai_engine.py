import json, os
import anthropic

SUBJECTS = ["Mathematics", "Science", "English", "Social Studies", "Computer"]

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))


def get_prediction(scores: dict, study_hours: float, sleep_hours: float) -> dict:
    """
    Call Claude to analyse student performance and return structured JSON.
    Falls back to a rule-based result if the API key is missing.
    """
    overall = round(sum(scores.values()) / len(scores))

    if not os.environ.get("ANTHROPIC_API_KEY"):
        return _fallback(scores, study_hours, sleep_hours, overall)

    prompt = f"""You are an AI student performance coach. A student provided these scores and habits:
Subjects: {', '.join(f"{k}: {v}%" for k, v in scores.items())}
Study hours today: {study_hours}h
Sleep last night: {sleep_hours}h
Overall average: {overall}%

Respond ONLY with a valid JSON object — no markdown fences, no extra text:
{{
  "status": "Excellent" | "Good" | "Average" | "Needs Improvement",
  "encouragement": "one short motivating sentence",
  "insights": [{{"type": "ok"|"fix"|"tip", "text": "concise insight"}}],
  "focus": "subject needing most attention",
  "suggestions": ["tip1", "tip2", "tip3"]
}}
Generate 4-5 insights. Keep text student-friendly and concise."""

    try:
        message = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = message.content[0].text.strip().replace("```json", "").replace("```", "")
        return json.loads(raw)
    except Exception:
        return _fallback(scores, study_hours, sleep_hours, overall)


def _fallback(scores, study_hours, sleep_hours, overall) -> dict:
    worst = min(scores, key=scores.get)
    status = ("Excellent" if overall >= 80 else
              "Good"      if overall >= 60 else
              "Average"   if overall >= 40 else "Needs Improvement")
    return {
        "status": status,
        "encouragement": ("You're doing great — keep this momentum!" if overall >= 70
                          else "Every expert was once a beginner — keep pushing!"),
        "insights": [
            {"type": "ok" if overall >= 60 else "fix",
             "text": f"Overall average of {overall}% {'shows solid understanding.' if overall >= 60 else 'indicates key areas need attention.'}"},
            {"type": "ok" if sleep_hours >= 7 else "fix",
             "text": (f"Good sleep of {sleep_hours}h supports memory retention."
                      if sleep_hours >= 7 else f"Only {sleep_hours}h of sleep — aim for 7-8h for better focus.")},
            {"type": "ok" if study_hours >= 4 else "fix",
             "text": (f"Studying {study_hours}h shows good dedication."
                      if study_hours >= 4 else f"Only {study_hours}h studied — try for at least 4-5h.")},
            {"type": "tip", "text": f"Prioritise {worst} ({scores[worst]}%) — it needs the most attention."}
        ],
        "focus": worst,
        "suggestions": [
            "Review weak topics for 30 minutes every day.",
            "Practice past papers and sample questions regularly.",
            "Take short 5-minute breaks every 45 minutes of study."
        ]
    }
