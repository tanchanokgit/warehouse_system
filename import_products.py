import pandas as pd
import pymysql

# =========================
# CONNECT DATABASE
# =========================
conn = pymysql.connect(
    host='127.0.0.1',
    port=3307,
    user='warehouse_user',
    password='1234',
    database='warehouse',
    charset='utf8mb4'
)

cursor = conn.cursor()

# =========================
# READ EXCEL FILE
# =========================
file = 'products.xlsx'
df = pd.read_excel(file)

# =========================
# INSERT INTO DATABASE
# =========================
for index, row in df.iterrows():

    sql = """
    INSERT INTO product (
        product_code,
        product_name,
        category,
        min_stock,
        max_stock,
        unit,
        budget_price,
        stock_qty,
        image,
        location
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    values = (
        f"P{index + 1:04}",

        str(row['product_name']),
        'General',

        int(row['min_stock']) if pd.notna(row['min_stock']) else 0,

        int(row['max_stock']) if pd.notna(row['max_stock']) else 0,

        str(row['unit']),

        float(row['budget_price']) if pd.notna(row['budget_price']) else 0,

        int(row['stock_qty']) if pd.notna(row['stock_qty']) else 0,

        str(row['adress']),   # image

        'Warehouse'           # location
    )

    cursor.execute(sql, values)

# =========================
# COMMIT + CLOSE
# =========================
conn.commit()
cursor.close()
conn.close()

print("✅ IMPORT SUCCESS")