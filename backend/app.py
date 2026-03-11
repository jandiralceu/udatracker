from flask import Flask, request, jsonify, send_from_directory
from flasgger import Swagger
from http import HTTPStatus
from backend.order_tracker import OrderTracker
from backend.in_memory_storage import InMemoryStorage

app = Flask(__name__, static_folder='../frontend')
swagger = Swagger(app, template={
    "info": {
        "title": "UdaTracker Order API",
        "description": "API for managing customer orders in the UdaTracker system.",
        "version": "1.0.0"
    }
})
in_memory_storage = InMemoryStorage()
order_tracker = OrderTracker(in_memory_storage)

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)

@app.route('/api/orders', methods=['POST'])
def add_order_api():
    """
    Create a new order.
    ---
    tags:
      - Orders
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - order_id
            - item_name
            - quantity
            - customer_id
          properties:
            order_id:
              type: string
              example: "ORD123"
            item_name:
              type: string
              example: "Wireless Mouse"
            quantity:
              type: integer
              example: 2
            customer_id:
              type: string
              example: "CUST99"
            status:
              type: string
              example: "pending"
    responses:
      201:
        description: Order created successfully
        schema:
          type: object
          properties:
            order_id:
              type: string
            status:
              type: string
      400:
        description: Validation error
        schema:
          type: object
          properties:
            error:
              type: string
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), HTTPStatus.BAD_REQUEST
    try:
        order = order_tracker.add_order(
            order_id=data.get("order_id", ""),
            item_name=data.get("item_name", ""),
            quantity=int(data.get("quantity", 0)),
            customer_id=data.get("customer_id", ""),
            status=data.get("status", "pending"),
        )
        return jsonify(order), HTTPStatus.CREATED
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), HTTPStatus.BAD_REQUEST

@app.route('/api/orders/<string:order_id>', methods=['GET'])
def get_order_api(order_id):
    """
    Retrieve a single order by its ID.
    ---
    tags:
      - Orders
    parameters:
      - name: order_id
        in: path
        type: string
        required: true
        description: The ID of the order to retrieve
    responses:
      200:
        description: Order details
        schema:
          type: object
          properties:
            order_id:
              type: string
            item_name:
              type: string
            quantity:
              type: integer
            customer_id:
              type: string
            status:
              type: string
      404:
        description: Order not found
        schema:
          type: object
          properties:
            error:
              type: string
    """
    try:
        order = order_tracker.get_order_by_id(order_id)
        return jsonify(order), HTTPStatus.OK
    except ValueError as e:
        return jsonify({"error": str(e)}), HTTPStatus.NOT_FOUND

@app.route('/api/orders/<string:order_id>/status', methods=['PUT'])
def update_order_status_api(order_id):
    """
    Update the status of an existing order.
    ---
    tags:
      - Orders
    parameters:
      - name: order_id
        in: path
        type: string
        required: true
        description: The ID of the order to update
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - new_status
          properties:
            new_status:
              type: string
              enum: [pending, processing, shipped]
    responses:
      200:
        description: Order status updated successfully
        schema:
          type: object
          properties:
            order_id:
              type: string
            status:
              type: string
      400:
        description: Invalid status or body
      404:
        description: Order not found
    """
    data = request.get_json()
    if not data or "new_status" not in data:
        return jsonify({"error": "Request must include 'new_status'."}), HTTPStatus.BAD_REQUEST
    try:
        updated = order_tracker.update_order_status(order_id, data["new_status"])
        return jsonify(updated), HTTPStatus.OK
    except ValueError as e:
        error_msg = str(e)
        status_code = HTTPStatus.NOT_FOUND if "not found" in error_msg.lower() else HTTPStatus.BAD_REQUEST
        return jsonify({"error": error_msg}), status_code

@app.route('/api/orders', methods=['GET'])
def list_orders_api():
    """
    List all orders, optionally filtered.
    ---
    tags:
      - Orders
    parameters:
      - name: status
        in: query
        type: string
        required: false
        description: Filter by order status (e.g., pending, shipped)
      - name: customer_id
        in: query
        type: string
        required: false
        description: Filter by customer ID
    responses:
      200:
        description: A list of orders
        schema:
          type: array
          items:
            type: object
            properties:
              order_id:
                type: string
              status:
                type: string
    """
    status = request.args.get("status")
    customer_id = request.args.get("customer_id")

    if customer_id:
        orders = order_tracker.list_orders_by_customer(customer_id, status=status)
    elif status:
        orders = order_tracker.list_orders_by_status(status)
    else:
        orders = order_tracker.list_all_orders()
    return jsonify(orders), HTTPStatus.OK

@app.route('/api/orders/<string:order_id>', methods=['DELETE'])
def delete_order_api(order_id):
    """
    Delete an order by its ID.
    ---
    tags:
      - Orders
    parameters:
      - name: order_id
        in: path
        type: string
        required: true
        description: The ID of the order to delete
    responses:
      200:
        description: Order deleted successfully
        schema:
          type: object
          properties:
            order_id:
              type: string
            status:
              type: string
      404:
        description: Order not found
    """
    try:
        deleted = order_tracker.delete_order(order_id)
        return jsonify(deleted), HTTPStatus.OK
    except ValueError as e:
        return jsonify({"error": str(e)}), HTTPStatus.NOT_FOUND

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=3200, debug=True)
