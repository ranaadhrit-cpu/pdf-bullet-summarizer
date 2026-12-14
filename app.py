
import os
import requests

from flask import Flask, render_template, request, jsonify
from pypdf import PdfReader

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

GEMINI_MODEL = "gemini-3.5-flash-lite"

GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{GEMINI_MODEL}:generateContent"
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/summarize", methods=["POST"])
def summarize():

    uploaded = request.files.get("pdf")

    if not uploaded or uploaded.filename == "":
        return jsonify({
            "error": "Please choose a PDF file first."
        }), 400

    if not uploaded.filename.lower().endswith(".pdf"):
        return jsonify({
            "error": "Only PDF files are supported."
        }), 400

    if not GEMINI_API_KEY:
        return jsonify({
            "error": "Gemini API key is not configured on the server."
        }), 503

    try:
        reader = PdfReader(uploaded.stream)

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        document_text = "\n".join(pages).strip()

        if not document_text:
            return jsonify({
                "error": "No selectable text was found. This may be a scanned PDF."
            }), 422

        # Limit document length
        max_chars = 90000

        if len(document_text) > max_chars:
            document_text = document_text[:max_chars] + (
                "\n\n[Document shortened because it is very long.]"
            )

        prompt = f"""
You are an expert PDF summarizer helping a student.

Summarize the following document accurately.

Instructions:
1. Use simple and understandable English.
2. Present the summary in bullet points.
3. Include the main purpose and key ideas.
4. Include important facts, figures and conclusions.
5. Use short headings wherever necessary.
6. Do not invent information.
7. Keep the summary concise but informative.

DOCUMENT:

{document_text}
"""

        response = requests.post(
            GEMINI_URL,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY
            },
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.3,
                    "maxOutputTokens": 4096
                }
            },
            timeout=180
        )

        if response.status_code != 200:
            app.logger.error(
                "Gemini API error: HTTP %s - %s",
                response.status_code,
                response.text[:1000]
            )

            if response.status_code == 429:
                return jsonify({
                    "error": "Gemini API free usage limit reached. Please try again later."
                }), 429

            if response.status_code in (401, 403):
                return jsonify({
                    "error": "Gemini API authentication or access error. Check your API key and model access."
                }), 502

            return jsonify({
                "error": "Gemini could not process this PDF. Please try again."
            }), 502

        result = response.json()

        candidates = result.get("candidates", [])

        if not candidates:
            return jsonify({
                "error": "Gemini did not generate a summary. Try another PDF."
            }), 500

        parts = candidates[0].get("content", {}).get("parts", [])

        summary = "\n".join(
            part.get("text", "")
            for part in parts
        ).strip()

        if not summary:
            return jsonify({
                "error": "Gemini returned an empty summary."
            }), 500

        return jsonify({
            "summary": summary
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Gemini took too long to respond. Try a smaller PDF."
        }), 504

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Could not connect to Gemini. Please try again."
        }), 503

    except Exception:
        app.logger.exception("PDF summarization failed")

        return jsonify({
            "error": "An unexpected error occurred while processing the PDF."
        }), 500


@app.errorhandler(413)
def too_large(_error):
    return jsonify({
        "error": "The PDF is larger than the 20 MB upload limit."
    }), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
