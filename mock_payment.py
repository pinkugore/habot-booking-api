from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/payment", methods=["POST"])
def payment():

    data = request.get_json()

    booking_id = data.get("booking_id")
    amount = data.get("amount")

    print("Payment received!")
    print("Booking ID:", booking_id)
    print("Amount:", amount)

    return jsonify({
        "status": "success",
        "message": "Payment successful",
        "booking_id": booking_id,
        "amount": amount
    })


if __name__ == "__main__":
    app.run(port=5001, debug=True)