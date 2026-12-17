import os, json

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
    text = "\n".join([
        "Headline: " + article.get("title",""),
        "Description: " + article.get("description",""),
        "Article text: " + article.get("content",""),
    ]).strip()
    key = _gemini_key()
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key)
            prompt = """Summarize only the supplied news text. Do not invent facts. Return valid JSON with keys summary (2-3 sentences) and takeaways (exactly 3 short strings). If the text is insufficient, say so.\n\n""" + text
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            raw = response.text.strip()
            if raw.startswith("```"):
                raw = raw.split("\n",1)[1].rsplit("```",1)[0]
            data = json.loads(raw)
            return {"summary":data.get("summary","Summary unavailable."), "takeaways":data.get("takeaways",[])}
        except Exception as exc:
            return {"summary":"AI summary could not be generated. Check your Gemini API key, model access, and quota. Article description: " + (article.get("description") or "Not provided."), "takeaways":["Review the original article.","Check the publication date and source.","Do not treat an incomplete summary as verified."]}
    fallback = article.get("description") or article.get("content") or "The source did not provide enough article text to create a summary."
    return {"summary":fallback, "takeaways":["Read the original article for full context.","Compare this report with independent sources.","The AI summarization key is not configured; this is the publisher description, not an AI-generated summary."]}
