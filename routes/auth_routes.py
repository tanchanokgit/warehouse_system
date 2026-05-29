from flask import (
    render_template,
    request,
    redirect,
    session
)

from db import get_connection


def register_auth_routes(app):

    @app.route("/")
    def index():
        return render_template("index.html")


    @app.route("/login", methods=["POST"])
    def login():

        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT *
                FROM users
                WHERE username = %s
                AND password = %s
            """, (username, password))

            user = cursor.fetchone()

            if user:
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["role"] = user["role"]

                if user["role"] == "admin":
                    return redirect("/admin")

                return redirect("/user")

            return "Login Failed"

        finally:
            cursor.close()
            conn.close()


    @app.route("/logout")
    def logout():
        session.clear()
        return redirect("/")
