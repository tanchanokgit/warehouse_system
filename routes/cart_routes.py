from flask import (
    jsonify,
    request,
    session,
    redirect,
    render_template
)

from db import get_connection


def register_cart_routes(app):
    # API CART FOR POPUP
    @app.route("/api/cart")
    def api_cart():

        if "user_id" not in session:
            return jsonify([])

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cart.id,
                   products.product_name,
                   products.image,
                   products.stock_qty,
                   cart.quantity
            FROM cart
            JOIN products
            ON cart.product_id = products.id
            WHERE cart.user_id = %s
        """, (user_id,))

        carts = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(carts)


    # REMOVE CART ITEM
    @app.route("/remove-cart/<int:cart_id>", methods=["POST"])
    def remove_cart(cart_id):

        if "user_id" not in session:
            return jsonify({"message": "กรุณา login"})

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM cart
            WHERE id=%s
            AND user_id=%s
        """, (cart_id, user_id))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({"message": "ลบสินค้าแล้ว"})
    # ADD TO CART
    @app.route("/request-product/<int:product_id>", methods=["POST"])
    def request_product(product_id):

        if "user_id" not in session:
            return jsonify({"message": "กรุณา login"}), 401

        data = request.json
        quantity = data["quantity"]

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        sql = """
        SELECT *
        FROM cart
        WHERE user_id=%s
        AND product_id=%s
        """

        cursor.execute(sql, (user_id, product_id))
        existing = cursor.fetchone()

        if existing:

            update_sql = """
            UPDATE cart
            SET quantity = quantity + %s
            WHERE id = %s
            """

            cursor.execute(update_sql, (
                quantity,
                existing["id"]
            ))

        else:

            insert_sql = """
            INSERT INTO cart(user_id, product_id, quantity)
            VALUES(%s, %s, %s)
            """

            cursor.execute(insert_sql, (
                user_id,
                product_id,
                quantity
            ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({"message": "เพิ่มเข้าตะกร้าแล้ว"})


    # CART PAGE
    @app.route("/cart")
    def cart_page():

        if "user_id" not in session:
            return redirect("/")

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        sql = """
        SELECT cart.id,
               products.product_name,
               products.image,
               products.stock_qty,
               cart.quantity
        FROM cart
        JOIN products
        ON cart.product_id = products.id
        WHERE cart.user_id = %s
        """

        cursor.execute(sql, (user_id,))
        carts = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "cart.html",
            carts=carts
        )


    # CHECKOUT
    @app.route("/checkout", methods=["POST"])
    def checkout():

        if "user_id" not in session:
            return jsonify({"message": "กรุณา login"})

        user_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM cart
            WHERE user_id=%s
        """, (user_id,))

        carts = cursor.fetchall()

        for c in carts:

            cursor.execute("""
                INSERT INTO withdraw_requests
                (user_id, product_id, quantity, status)

                VALUES(%s,%s,%s,'pending')
            """, (
                user_id,
                c["product_id"],
                c["quantity"]
            ))

        cursor.execute("""
            DELETE FROM cart
            WHERE user_id=%s
        """, (user_id,))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({"message": "ส่งคำขอเบิกสำเร็จ"})