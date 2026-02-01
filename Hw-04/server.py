from flask import Flask
from flask import jsonify
from flask import request
from controllers import operation
from dotenv import dotenv_values

app = Flask(__name__)

def get_port() -> int:
    config = dotenv_values(".env")
    if "PORT" in config:
        return config["PORT"]
    return 5000

@app.route("/")
def server_info() -> str:
    return "My server"

@app.route("/author")
def author():
    author = {
        "name": "Dasha",
        "course": 2,
        "age": 20,
    }
    return jsonify(author)

@app.route("/sum")
def runner():
    a = request.args.get('a', type=int)
    b = request.args.get('b', type=int)
    return jsonify({'sum': operation(a, b)})

if __name__ == "__main__":
    app.run(debug=True, port=get_port())