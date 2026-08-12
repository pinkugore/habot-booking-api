import requests
import logging


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


def initiate_payment(booking_id, amount):

    try:

        response = requests.post(
            "http://127.0.0.1:5001/payment",
            json={
                "booking_id": booking_id,
                "amount": amount
            },
            timeout=5
        )

        response.raise_for_status()

        logger.info(
            f"Payment initiated for booking {booking_id}"
        )

        return {
            "status": "success",
            "gateway_response": response.json()
        }

    except requests.exceptions.RequestException as e:

        logger.error(
            f"Payment gateway error for booking {booking_id}: {e}"
        )

        return {
            "status": "error",
            "message": str(e)
        }