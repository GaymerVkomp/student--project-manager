from flask import Flask, Response, redirect, render_template, url_for

app = Flask(__name__)


@app.route("/")
def index() -> Response:
    return redirect(url_for("login"))


@app.route("/login")
def login() -> str:
    return render_template("login.html")


@app.route("/projects")
def projects() -> str:
    return render_template("projects.html")


@app.route("/tasks")
def tasks() -> str:
    return render_template("tasks.html")


if __name__ == "__main__":
    app.run()
