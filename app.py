from flask import Flask, render_template, request, jsonify
import google.generativeai as genai  # Gemini SDK
import os
import re

app = Flask(__name__)

# Configure your Gemini API key
genai.configure(api_key="AIzaSyAQI0cch61lzTxaZWhZtLfiMvUzWzLGEmA")

# Initialize Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

# Enhance natural language input
def enhance_user_query(raw_query: str) -> str:
    query = raw_query.strip()
    if re.search(r"who is [a-z\s]+ (at|from|working at|works at)", query, re.IGNORECASE):
        return (
            f"{query}? Please provide factual details if publicly available. "
            f"If not, explain that respectfully and do not generate examples, placeholders, or code."
        )
    if query.lower().startswith("how to") or query.lower().startswith("how do i"):
        return (
            f"{query}? Give a clear step-by-step explanation. Include code snippets or commands if needed. "
            f"Make it friendly, practical, and structured for a reader."
        )
    return (
        f"{query}? Provide a natural, human-readable response. Only include formatting or examples if truly necessary."
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    user_query = data.get("query", "")
    enhanced_query = enhance_user_query(user_query)

    # Query type detection
    is_tutorial = bool(re.match(r"^(how to|how do i)", user_query.strip(), re.IGNORECASE))
    is_person_lookup = bool(re.search(r"who is [a-z\s]+ (at|from|working at|works at)", user_query, re.IGNORECASE))

    # Prompt switching
    if is_tutorial:
        prompt = f"""
        Act like a web instructor. Generate clean, readable HTML and inline CSS showing a step-by-step explanation of:
        \"{enhanced_query}\"

        Use <h1>, <h2>, <p>, <pre><code> for clarity, and inline CSS for styling. Return HTML only — no Markdown or commentary.
        """
    elif is_person_lookup:
        prompt = f"""
        Someone asked: \"{user_query}\"

        Respond naturally and factually. If no public info is available, politely explain that. Do not generate HTML, examples, or code.
        Just answer in plain text as a helpful assistant.
        """
    else:
        prompt = f"""
        Respond naturally to the query: \"{user_query}\"

        If it's technical, feel free to include code. Avoid full-page templates unless clearly requested.
        Use <h1>, <h2>, <p>, <pre><code> and inline CSS only if helpful. Return HTML only — no Markdown or extra explanations.
        """

    try:
        response = model.generate_content(prompt)
        response_text = response.text if response and response.text else "Sorry, I couldn't generate a response."
        return jsonify({"html": response_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
