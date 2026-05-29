from flask import (
    request,
    jsonify,
    session,
    redirect,
    render_template
)

from db import get_connection


def register_request_routes(app):

    # ==========================
    # USER REQUEST PRODUCT
    # ==========================
    @app.route('/request-product/<int:product_id>', methods=['POST'])
    def create_withdraw_request(product_id):

        if "user_id" not in session:
            return jsonify({
                "success": False,
                "message": "กรุณาเข้าสู่ระบบก่อน"
            }), 401

        data = request.get_json()
        quantity = int(data.get("quantity", 1))

        if quantity <= 0:
            return jsonify({
                "success": False,
                "message": "จำนวนไม่ถูกต้อง"
            })

        conn = get_connection()
        cursor = conn.cursor()

        try:

            # เช็กสินค้า
            cursor.execute("""
                SELECT *
                FROM products
                WHERE id = %s
            """, (product_id,))

            product = cursor.fetchone()

            if not product:
                return jsonify({
                    "success": False,
                    "message": "ไม่พบสินค้า"
                })

            # ยังไม่ตัด stock
            cursor.execute("""
                INSERT INTO withdraw_requests
                (
                    user_id,
                    product_id,
                    quantity,
                    status,
                    created_at
                )
                VALUES (%s, %s, %s, %s, NOW())
            """, (
                session["user_id"],
                product_id,
                quantity,
                "pending"
            ))

            conn.commit()

            return jsonify({
                "success": True,
                "message":
                "ส่งคำขอเบิกแล้ว รอแอดมินอนุมัติ"
            })

        except Exception as e:

            conn.rollback()

            return jsonify({
                "success": False,
                "message": str(e)
            })

        finally:
            cursor.close()
            conn.close()


    # ==========================
    # ADMIN PAGE
    # ==========================
    @app.route("/admin/withdraw-requests")
    def admin_withdraw_requests():

        if session.get("role") != "admin":
            return redirect("/")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                wr.id,
                wr.quantity,
                wr.status,
                wr.created_at,
                p.product_name,
                p.stock_qty
            FROM withdraw_requests wr
            JOIN products p
                ON wr.product_id = p.id
            ORDER BY wr.created_at DESC
        """)

        requests = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            "admin_requests.html",
            requests=requests
        )


    # ==========================
    # APPROVE REQUEST
    # ==========================
    @app.route(
        "/admin/approve-request/<int:request_id>",
        methods=["POST"]
    )
    def approve_request(request_id):

        if session.get("role") != "admin":
            return jsonify({
                "success": False,
                "message": "ไม่มีสิทธิ์"
            })

        conn = get_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                SELECT
                    wr.id,
                    wr.product_id,
                    wr.quantity,
                    wr.status,
                    p.stock_qty,
                    p.product_name
                FROM withdraw_requests wr
                JOIN products p
                    ON wr.product_id = p.id
                WHERE wr.id = %s
            """, (request_id,))

            req = cursor.fetchone()

            if not req:
                return jsonify({
                    "success": False,
                    "message": "ไม่พบคำขอ"
                })

            if req["status"] != "pending":
                return jsonify({
                    "success": False,
                    "message":
                    "รายการนี้ดำเนินการแล้ว"
                })

            # เช็ก stock
            if req["stock_qty"] < req["quantity"]:
                return jsonify({
                    "success": False,
                    "message":
                    "Stock ไม่เพียงพอ"
                })

            # ตัด stock
            cursor.execute("""
                UPDATE products
                SET stock_qty =
                    stock_qty - %s
                WHERE id = %s
            """, (
                req["quantity"],
                req["product_id"]
            ))

            # เปลี่ยน status
            cursor.execute("""
                UPDATE withdraw_requests
                SET status = 'approved'
                WHERE id = %s
            """, (request_id,))

            conn.commit()

            return jsonify({
                "success": True,
                "message":
                "อนุมัติสำเร็จ"
            })

        except Exception as e:

            conn.rollback()

            return jsonify({
                "success": False,
                "message": str(e)
            })

        finally:
            cursor.close()
            conn.close()


    # ==========================
    # REJECT REQUEST
    # ==========================
    @app.route(
        "/admin/reject-request/<int:request_id>",
        methods=["POST"]
    )
    def reject_request(request_id):

        if session.get("role") != "admin":
            return jsonify({
                "success": False,
                "message": "ไม่มีสิทธิ์"
            })

        conn = get_connection()
        cursor = conn.cursor()

        try:

            cursor.execute("""
                UPDATE withdraw_requests
                SET status = 'rejected'
                WHERE id = %s
                AND status = 'pending'
            """, (request_id,))

            conn.commit()

            return jsonify({
                "success": True,
                "message":
                "ปฏิเสธคำขอแล้ว"
            })

        except Exception as e:

            conn.rollback()

            return jsonify({
                "success": False,
                "message": str(e)
            })

        finally:
            cursor.close()
            conn.close()