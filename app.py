from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
# Database setup
def init_db():
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            billNumber TEXT,
            customerName TEXT,
            phoneNumber TEXT,
            deliveryAddress TEXT,
            deliveryDate TEXT,
            clothType TEXT,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

from flask import render_template

@app.route("/")
def index():
    return render_template("index.html")

# ✅ FIXED Add Order
@app.route('/add_order', methods=['POST'])
def add_order():
    data = request.json

    # ✅ SAFE ACCESS (no more KeyError)
    billNumber = data.get('billNumber', '')
    customerName = data.get('customerName', '')
    phoneNumber = data.get('phoneNumber', '')
    deliveryAddress = data.get('deliveryAddress', '')
    deliveryDate = data.get('deliveryDate', '')
    clothType = data.get('clothType', '')
    status = data.get('status', 'Pending')   # 🔥 important fix

    conn = sqlite3.connect('orders.db')
    c = conn.cursor()

    c.execute('''
        INSERT INTO orders 
        (billNumber, customerName, phoneNumber, deliveryAddress, deliveryDate, clothType, status)
        VALUES (?, ?, ?, ?, ?, ?,?)
    ''', (billNumber, customerName, phoneNumber, deliveryAddress, deliveryDate,clothType, status))

    conn.commit()
    conn.close()

    return jsonify({'message': 'Order added successfully'})


# Get Orders
@app.route('/get_orders')
def get_orders():
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute('SELECT * FROM orders ORDER BY id DESC')
    rows = c.fetchall()
    conn.close()

    orders = []
    for row in rows:
        orders.append({
            'id': row[0],
            'billNumber': row[1],
            'customerName': row[2],
            'phoneNumber': row[3],
            'deliveryAddress': row[4],
            'deliveryDate': row[5],
            'clothType': row[6],
            'status': row[7]
        })

    return jsonify(orders)


# Delete Order
@app.route('/delete_order/<int:id>', methods=['DELETE'])
def delete_order(id):
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute('DELETE FROM orders WHERE id=?', (id,))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Deleted'})


# ✅ FIXED Status Update
@app.route('/mark_delivered/<int:id>', methods=['PUT'])
def mark_delivered(id):
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()

    # better readable status
    c.execute('UPDATE orders SET status=? WHERE id=?', ('Delivered', id))

    conn.commit()
    conn.close()

    return jsonify({'message': 'Updated'})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
