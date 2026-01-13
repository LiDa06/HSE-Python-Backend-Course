from flask import Flask
from flask import jsonify
from dotenv import dotenv_values

app = Flask(__name__)

def get_port():
    config = dotenv_values(".env")
    if "PORT" in config:
        return config["PORT"]
    return 5000

@app.route("/")
def server_info():
    return "My server"

@app.route("/author")
def author():
    author = {
        "name": "Dasha",
        "course": 2,
        "age": 20,
    }
    return jsonify(author)

if __name__ == "__main__":
    app.run(debug=True, port=get_port())