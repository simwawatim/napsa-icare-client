import requests


def send_callback(bulk_request, results):
    payload = {
        "returnReference": bulk_request.reference_number,
        "status": bulk_request.status,
        "results": results
    }

    try:
        requests.post(
            bulk_request.callback_url,
            json=payload,
            timeout=5
        )
    except requests.exceptions.RequestException:
        pass  
