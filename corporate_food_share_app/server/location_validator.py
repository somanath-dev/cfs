# server/location_validator.py
from geopy.distance import geodesic
from shared.config import OFFICE_LOCATION

def is_within_range(user_lat, user_lon, radius_meters=500):
    user_location = (user_lat, user_lon)
    distance = geodesic(user_location, OFFICE_LOCATION).meters
    return distance <= radius_meters

