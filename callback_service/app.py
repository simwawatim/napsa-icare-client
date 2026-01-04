from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import logging

app = Flask(__name__)
CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    supports_credentials=True,
    allow_headers="*",
    methods=["GET", "POST", "OPTIONS"]
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [CALLBACK] %(message)s"
)

@app.route("/icare-thirdparty/callback-test", methods=["POST", "OPTIONS"])
def napsa_callback():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid or empty JSON payload"
        }), 400

    required_fields = ["returnReference", "status", "results"]
    for field in required_fields:
        if field not in data:
            return jsonify({
                "success": False,
                "message": f"Missing field: {field}"
            }), 400

    logging.info("Callback received")
    logging.info(f"Return Reference: {data['returnReference']}")
    logging.info(f"Status: {data['status']}")
    logging.info(f"Results count: {len(data['results'])}")

    for item in data["results"]:
        logging.info(
            f"SSN: {item.get('ssn')} | "
            f"Status: {item.get('status')} | "
            f"Ref: {item.get('reference', '-')}"
        )

    return jsonify({
        "success": True,
        "message": "Callback received successfully",
        "timestamp": datetime.utcnow().isoformat()
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "OK"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9951, debug=True)
