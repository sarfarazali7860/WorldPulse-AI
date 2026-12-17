
import os
import json
import re

MODEL_NAME = "gemini-3.8-flash"


def _gemini_key():
    key = os.getenv("GEMINI_API_KEY", "")

    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            pass

    return key


def summarize_article(article):
    description = article.get("description") or ""
    content = article.get("content") or ""

    text = "\n".join([
        "Headline: " + (article.get("title") or ""),
        "Description: " + description,
        "Article text: " + content,
    ])

    key = _gemini_key()

    if not key:
        return {
            "summary": description or "No article description available.",
            "takeaways": [
                "Read the original article.",
                "Compare information with independent sources.",
                "Gemini API key is not configured."
            ]
        }

    try:
        from google import genai

        client = genai.Client(api_key=key)

        prompt = """
        Summarize only the supplied news information.
        Do not invent facts.

        Return valid JSON with:
        - summary: 2-3 sentences
        - takeaways: exactly 3 short strings

        If information is insufficient, clearly mention it.

        NEWS:
        """ + text

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        raw = response.text

        if not raw:
            raise ValueError("Gemini returned an empty response.")

        raw = raw.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        data = json.loads(raw)

        summary = data.get("summary", "")
        takeaways = data.get("takeaways", [])

        if not summary or not isinstance(takeaways, list):
            raise ValueError("Invalid JSON response from Gemini.")

        return {
            "summary": summary,
            "takeaways": takeaways[:3]
        }

    except Exception as exc:
        return {
            "summary": (
                "AI summary could not be generated. "
                "Technical error: " + str(exc) +
                " | Article description: " +
                (description or "Not provided.")
            ),
            "takeaways": [
                "Review the original article.",
                "Check the publication date and source.",
                "Do not treat an incomplete summary as verified."
            ]
        }
