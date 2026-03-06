"""
MarkItDown API Server for Peril Claims Engine
Accepts file uploads (PDF, DOCX, XLSX, PPTX, images)
Returns clean Markdown text via Microsoft MarkItDown

Deploy to Railway.app, Render.com, or any Docker host.
"""

import os
import tempfile
from flask import Flask, request, jsonify
from markitdown import MarkItDown

app = Flask(__name__)
md = MarkItDown()

# Simple API key auth
API_KEY = os.environ.get("MARKITDOWN_API_KEY", "peril-docbot-2026")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "markitdown-api"})

@app.route("/convert", methods=["POST"])
def convert():
    # Auth check
    auth = request.headers.get("Authorization", "")
    if auth != f"Bearer {API_KEY}":
        return jsonify({"error": "Unauthorized"}), 401

    # File check
    if "file" not in request.files:
        return jsonify({"error": "No file provided. Send as multipart/form-data with key 'file'"}), 400

    uploaded = request.files["file"]
    if uploaded.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    # Save to temp, convert, return
    try:
        suffix = os.path.splitext(uploaded.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            uploaded.save(tmp.name)
            tmp_path = tmp.name

        result = md.convert(tmp_path)

        os.unlink(tmp_path)

        return jsonify({
            "success": True,
            "filename": uploaded.filename,
            "markdown": result.text_content,
            "title": getattr(result, "title", None)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
