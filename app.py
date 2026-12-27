from flask import Flask, render_template, request, jsonify
from rag import ask_hospital_bot

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()

        print("=" * 60)
        print("Received Data:", data)

        user_message = data.get("message", "")

        print("User:", user_message)

        response = ask_hospital_bot(user_message)

        print("Bot:", response)

        return jsonify({"response": response})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"response": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)