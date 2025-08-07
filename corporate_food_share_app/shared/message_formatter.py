# shared/message_formatter.py
from shared.config import SERVER_IP

def format_post_message(name, food, qty, office, time, notes, lat, lon, contact):
    return f"POST:{name}|{food}|{qty}|{office}|{time}|{notes}|{lat}|{lon}|{contact}"

def parse_post_message(msg):
    try:
        _, details = msg.split("POST:", 1)
        parts = details.split("|")
        return {
            'name': parts[0],
            'food': parts[1],
            'qty': parts[2],
            'office': parts[3],
            'time': parts[4],
            'notes': parts[5],
            'lat': float(parts[6]),
            'lon': float(parts[7]),
            'contact': parts[8],
            'id': str(uuid.uuid4())[:8]  # Short unique ID for provider
        }
    except Exception:
        return None

