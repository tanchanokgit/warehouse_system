# admin_routes.py

from flask import (
    render_template,
    request,
    redirect,
    session
)

from db import get_connection


def register_admin_routes(app):

    @app.route("/admin")
    def admin_page():

        if "user_id" not in session:
            return redirect("/")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) AS total_products
            FROM products
        """)
        total_products = cursor.fetchone()["total_products"]

        cursor.execute("""
            SELECT COUNT(*) AS pending_requests
            FROM withdraw_requests
            WHERE status='pending'
        """)
        pending_requests = cursor.fetchone()["pending_requests"]

        cursor.execute("""
            SELECT COUNT(*) AS total_users
            FROM users
        """)
        total_users = cursor.fetchone()["total_users"]

        cursor.execute("""
            SELECT COUNT(*) AS low_stock
            FROM products
            WHERE stock_qty <= 0
        """)
        low_stock = cursor.fetchone()["low_stock"]

        cursor.execute("""
            SELECT wr.id,
                   u.username,
                   p.product_name,
                   wr.quantity,
                   wr.status
            FROM withdraw_requests wr
            JOIN users u ON wr.user_id = u.id
            JOIN products p ON wr.product_id = p.id
            WHERE wr.status='pending'
            ORDER BY wr.id DESC
        """)
        requests = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "admin.html",
            total_products=total_products,
            pending_requests=pending_requests,
            total_users=total_users,
            low_stock=low_stock,
            requests=requests
        )

    @app.route("/manage-stock")
    def manage_stock():

        if "user_id" not in session:
            return redirect("/")

        search = request.args.get("search", "")

        conn = get_connection()
        cursor = conn.cursor()

        if search:
            cursor.execute("""
                SELECT *
                FROM products
                WHERE product_name LIKE %s
                   OR id LIKE %s
                   OR stock_qty LIKE %s
                ORDER BY id ASC
            """, (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            ))
        else:
            cursor.execute("""
                SELECT *
                FROM products
                ORDER BY id ASC
            """)

        products = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "manage_stock.html",
            products=products,
            search=search
        )

    @app.route("/add-product", methods=["POST"])
    def add_product():

        if "user_id" not in session:
            return redirect("/")

        product_name = request.form.get("product_name")
        stock_qty = request.form.get("stock_qty")
        image = request.form.get("image")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO products
            (product_name, stock_qty, image)
            VALUES (%s, %s, %s)
        """, (
            product_name,
            stock_qty,
            image
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/manage-stock")

    @app.route("/update-product/<int:product_id>", methods=["POST"])
    def update_product(product_id):

        if "user_id" not in session:
            return redirect("/")

        product_name = request.form.get("product_name")
        stock_qty = request.form.get("stock_qty")
        image = request.form.get("image")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE products
            SET product_name=%s,
                stock_qty=%s,
                image=%s
            WHERE id=%s
        """, (
            product_name,
            stock_qty,
            image,
            product_id
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/manage-stock")

    @app.route("/delete-product/<int:product_id>")
    def delete_product(product_id):

        if "user_id" not in session:
            return redirect("/")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM cart
            WHERE product_id=%s
        """, (product_id,))

        cursor.execute("""
            DELETE FROM withdraw_requests
            WHERE product_id=%s
        """, (product_id,))

        cursor.execute("""
            DELETE FROM products
            WHERE id=%s
        """, (product_id,))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/manage-stock")

    @app.route("/request-history")
    def request_history():

        if "user_id" not in session:
            return redirect("/")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                u.username,
                p.product_name,
                wr.quantity,
                wr.status,
                wr.created_at
            FROM withdraw_requests wr
            JOIN users u
                ON wr.user_id = u.id
            JOIN products p
                ON wr.product_id = p.id
            ORDER BY wr.created_at DESC
        """)

        requests = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "request_history.html",
            requests=requests
        )