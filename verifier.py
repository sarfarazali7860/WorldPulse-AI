import os, json

def _key():
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            pass
    return key

def assess_article(article):
    source_text = "\n".join([article.get("title",""), article.get("description",""), article.get("content","")])
    key = _key()
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key)
            prompt = """You are an evidence-cautious news assessment assistant. You have ONLY one article and cannot independently browse other sources. Do NOT label its claims Verified or Disputed based on this article alone. Return JSON keys: status (must be Unverified), reason (explain that independent corroboration is unavailable), claims (up to 3 factual claims extracted from the text). Text:\n""" + source_text
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            raw = response.text.strip()
            if raw.startswith("```"): raw = raw.split("\n",1)[1].rsplit("```",1)[0]
            data = json.loads(raw)
            return {"status":"Unverified", "reason":data.get("reason","Independent corroboration is not available."), "claims":data.get("claims",[])}
        except Exception:
            pass
    return {"status":"Unverified", "reason":"Only one article is available. Independent corroboration and primary evidence have not been checked.", "claims":[article.get("title","No headline available.")] if article.get("title") else []}
