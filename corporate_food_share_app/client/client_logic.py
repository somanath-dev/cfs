import json
import socket
from shared.config import SERVER_IP, SERVER_PORT
from client.location_utils import is_within_range


def send_post(name, food, qty, office, time, notes, lat, lon, contact, provider_id):
    print(f"[DEBUG] Lat: {lat}, Lon: {lon}")
    if not is_within_range(lat, lon):
        print("[DEBUG] Location check failed in client.")
        return "You are too far from the office (must be within 500m)."

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, SERVER_PORT))

        message = {
            "command": "POST",
            "data": {
                "name": name,
                "food": food,
                "qty": qty,
                "office": office,
                "time": time,
                "notes": notes,
                "lat": lat,
                "lon": lon,
                "contact": contact,
                "provider_id": provider_id
            }
        }

        s.sendall(json.dumps(message).encode())
        response = s.recv(1024).decode()
        s.close()
        return response
    except Exception as e:
        return f"Error: {str(e)}"


def send_show():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, SERVER_PORT))
        s.sendall(json.dumps({"command": "SHOW"}).encode())
        data = s.recv(4096).decode()
        s.close()
        return data
    except Exception as e:
        return f"Error: {str(e)}"


def send_order_request(listing_no, receiver_name, receiver_contact, receiver_id):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, SERVER_PORT))

        message = {
            "command": "ORDER",
            "listing_no": listing_no,
            "receiver": receiver_name,
            "receiver_contact": receiver_contact,
            "receiver_id": receiver_id
        }

        s.sendall(json.dumps(message).encode())
        response = s.recv(1024).decode()
        s.close()
        return response
    except Exception as e:
        return f"Error: {str(e)}"


# --- Add-on: Safe wrapper to prevent self-ordering ---

def get_listing_by_no(listing_no):
    try:
        listings_data = json.loads(send_show())
        if isinstance(listings_data, list):
            for item in listings_data:
                if str(item.get("listing_no")) == str(listing_no):
                    return item
    except Exception as e:
        print(f"[DEBUG] Failed to get listing data: {str(e)}")
    return None


def safe_send_order_request(listing_no, receiver_name, receiver_contact, receiver_id):
    listing = get_listing_by_no(listing_no)
    if not listing:
        return "Error: Listing not found."

    provider_id = listing.get("provider_id")
    if provider_id == receiver_id:
        return "Error: You cannot order your own listed food."

    return send_order_request(listing_no, receiver_name, receiver_contact, receiver_id)
