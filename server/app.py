
import requests

from flask import Flask, jsonify, request
from flask_cors import CORS

from config import Config
from rag_service import answer_question


app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": Config.CLIENT_ORIGIN
        }
    },
)


@app.get("/api/health")
def health():
    """Confirm that the backend is running."""

    return jsonify({
        "status": "ok",
        "message": "Backend is running.",
    }), 200


@app.post("/api/ask")
def ask_question():
    """Validate a question and return a RAG-generated response."""

    data = request.get_json(silent=True)

    # Reject missing or incorrectly structured JSON.
    if not isinstance(data, dict):
        return jsonify({
            "error": "A JSON object containing a question is required.",
            "sources": [],
        }), 400

    question = data.get("question")

    # Validate the question before calling the AI workflow.
    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Question is required.",
            "sources": [],
        }), 400

    question = question.strip()

    try:
        result = answer_question(question)

        return jsonify(result), 200

    except requests.exceptions.Timeout:
        app.logger.exception("Local model request timed out.")

        return jsonify({
            "error": (
                "The local AI model took too long to respond. "
                "Please try again."
            ),
            "sources": [],
        }), 504

    except requests.exceptions.RequestException:
        app.logger.exception("Local model service request failed.")

        return jsonify({
            "error": (
                "Could not communicate with the local AI model. "
                "Confirm that Ollama is running."
            ),
            "sources": [],
        }), 502

    except Exception:
        app.logger.exception("Unexpected RAG workflow error.")

        return jsonify({
            "error": (
                "The knowledge assistant encountered an internal error."
            ),
            "sources": [],
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5555)
