@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    item_id = data["itemId"]
    qty = int(data["quantity"])

    cur = mysql.connection.cursor()

    # ดึง stock ปัจจุบัน
    cur.execute("SELECT stock FROM items WHERE id = %s", (item_id,))
    item = cur.fetchone()

    if not item:
        return jsonify({"error": "ไม่พบสินค้า"}), 404

    stock = item[0]

    if stock < qty:
        return jsonify({"error": "ของไม่พอ"}), 400

    # ลด stock
    cur.execute(
        "UPDATE items SET stock = stock - %s WHERE id = %s",
        (qty, item_id)
    )

    # log
    cur.execute(
        "INSERT INTO withdraw_logs(item_id, quantity) VALUES (%s, %s)",
        (item_id, qty)
    )

    mysql.connection.commit()

    return jsonify({"message": "success"})
@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    item_id = data["itemId"]
    qty = int(data["quantity"])

    cur = mysql.connection.cursor()

    # ดึง stock ปัจจุบัน
    cur.execute("SELECT stock FROM items WHERE id = %s", (item_id,))
    item = cur.fetchone()

    if not item:
        return jsonify({"error": "ไม่พบสินค้า"}), 404

    stock = item[0]

    if stock < qty:
        return jsonify({"error": "ของไม่พอ"}), 400

    # ลด stock
    cur.execute(
        "UPDATE items SET stock = stock - %s WHERE id = %s",
        (qty, item_id)
    )

    # log
    cur.execute(
        "INSERT INTO withdraw_logs(item_id, quantity) VALUES (%s, %s)",
        (item_id, qty)
    )

    mysql.connection.commit()

    return jsonify({"message": "success"})