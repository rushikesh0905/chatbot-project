from flask import Flask, render_template, request, jsonify
from logic.chatbot import ingest_file, process_user_query, get_context

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")
    link = request.form.get("link")
    if file:
        ingest_file(file, input_type="file")
        return jsonify({"status": "success", "msg": "File uploaded!"})
    elif link:
        ingest_file(link, input_type="link")
        return jsonify({"status": "success", "msg": "Link uploaded!"})
    return jsonify({"status": "error", "msg": "No file or link provided."})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_query = data.get("message", "")
    context = get_context()
    response = process_user_query(user_query, context)
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(debug=True)