from flask import Flask, request, jsonify
import openai
from PyPDF2 import PdfReader
from io import BytesIO
import base64
import os

app = Flask(__name__)

# Use environment variable for your API key
openai.api_key = os.getenv("OPENAI_API_KEY")

@app.route("/extract", methods=["POST"])
def extract_pdf():
    data = request.get_json()
    pdf_b64 = data.get("pdf_base64")
    if not pdf_b64:
        return jsonify({"error": "No PDF data provided"}), 400

    try:
        pdf_data = base64.b64decode(pdf_b64)
        reader = PdfReader(BytesIO(pdf_data))
        text = "\n".join([p.extract_text() or "" for p in reader.pages])
    except Exception as e:
        return jsonify({"error": f"PDF read failed: {e}"}), 500

    try:
        prompt = (
            "Extract key details (title, part numbers, dimensions, materials, etc.) from this PDF:\n\n"
            f"{text[:15000]}"
        )

        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )

        ai_summary = response["choices"][0]["message"]["content"]
        return jsonify({"summary": ai_summary})

    except Exception as e:
        return jsonify({"error": f"AI request failed: {e}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)