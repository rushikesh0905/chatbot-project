from flask import Flask, render_template, request, jsonify
from logic.chatbot import ingest_file, process_user_query, get_context

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")  # make sure you have templates/index.html

@app.route("/upload", methods=["POST"])
def upload():
    """Handle file or link uploads."""
    file = request.files.get("file")
    link = request.form.get("link")

    try:
        if file:
            text = ingest_file(file, input_type="file")
            return jsonify({"status": "success", "msg": "File uploaded!", "preview": text[:300]})
        elif link:
            text = ingest_file(link, input_type="link")
            return jsonify({"status": "success", "msg": "Link uploaded!", "preview": text[:300]})
        else:
            return jsonify({"status": "error", "msg": "No file or link provided."})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)})

@app.route("/chat", methods=["POST"])
def chat():
    """Process chat queries."""
    data = request.get_json()
    user_query = data.get("message", "")
    context = get_context()
    response = process_user_query(user_query, context)
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(debug=True)
