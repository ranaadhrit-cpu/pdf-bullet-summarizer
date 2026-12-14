
import requests
from flask import Flask, render_template, request, jsonify
from pypdf import PdfReader

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/summarize", methods=["POST"])
def summarize():

    uploaded = request.files.get("pdf")

    if not uploaded or uploaded.filename == "":
        return jsonify({"error": "Please choose a PDF file first."}), 400

    if not uploaded.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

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
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=(10, 600)
        )

        response.raise_for_status()

        result = response.json()

        summary = result.get("response", "").strip()

        if not summary:
            return jsonify({
                "error": "Ollama returned an empty summary."
            }), 500

        return jsonify({"summary": summary})

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Cannot connect to Ollama. Make sure Ollama is running."
        }), 503

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Ollama took too long to respond. Try a smaller PDF."
        }), 504

    except Exception as exc:
        app.logger.exception("PDF summarization failed")
        return jsonify({
            "error": f"Could not summarize this PDF: {str(exc)}"
        }), 500


@app.errorhandler(413)
def too_large(_error):
    return jsonify({
        "error": "The PDF is larger than the 20 MB upload limit."
    }), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=80, debug=True)
