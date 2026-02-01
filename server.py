from flask import Flask, jsonify, request
from dotenv import dotenv_values
from typing import Any

from controllers import operation

app = Flask(__name__)


def get_port() -> int:
    config = dotenv_values(".env")
    port_value: Any = config.get("PORT")
    if port_value is None:
        return 5000
    try:
        return int(port_value)
    except ValueError:
        return 5000


def get_debug() -> bool:
    config = dotenv_values(".env")
    debug_value: Any = config.get("DEBUG")
    if debug_value is None:
        return True
    return str(debug_value).strip().lower() in ("1", "true", "yes", "y", "on")


@app.route("/")
def server_info() -> str:
    return "My server"


@app.route("/author")
def author():
    author_data = {
        "name": "Peter",
        "course": 2,
        "age": 19,
    }
    return jsonify(author_data)


@app.route("/sum")
def runner():
    a = request.args.get("a", type=int)
    b = request.args.get("b", type=int)
    return jsonify({"sum": operation(a, b)})


if __name__ == "__main__":
    app.run(debug=get_debug(), port=get_port())
