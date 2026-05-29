from flask import (
    render_template,
    redirect,
    session
)

from db import get_connection


def register_user_routes(app):

    # USER PAGE
    @app.route("/user")
    def user_page():

        if "user_id" not in session:
            return redirect("/")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM products
        """)

        products = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "user.html",
            products=products
        )


    # USER REQUEST HISTORY
    @app.route("/user/request-history")
    def user_request_history():

        if "user_id" not in session:
            return redirect("/")

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                wr.id,
                p.product_name,
                wr.quantity,
                wr.status,
                wr.created_at
            FROM withdraw_requests wr
            JOIN products p
            ON wr.product_id = p.id
            WHERE wr.user_id = %s
            ORDER BY wr.created_at DESC
        """, (user_id,))

        requests = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "user_request_history.html",
            requests=requests
        )