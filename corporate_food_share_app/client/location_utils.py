
from shared.config import OFFICE_LOCATION
from geopy.distance import geodesic

def is_within_range(user_lat, user_lon, radius_meters=500):
    try:
        user_location = (float(user_lat), float(user_lon))
        office_location = (float(OFFICE_LOCATION[0]), float(OFFICE_LOCATION[1]))
        distance = geodesic(user_location, office_location).meters
        print(f"[DEBUG] User Location: {user_location}")
        print(f"[DEBUG] Office Location: {office_location}")
        print(f"[DEBUG] Distance: {distance} meters")
        return distance <= radius_meters
    except Exception as e:
        print(f"[ERROR] Location check failed: {e}")
        return False


