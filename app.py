
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Incorrect homepage content"

@app.route("/health")
def health():
    return jsonify({
        "status": "unhealthy",
        "application": "pr-source-app"
    })
@app.route("/about")
def about():
    return "This is the About page of my Flask application."

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
