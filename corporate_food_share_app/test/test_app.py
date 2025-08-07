import unittest
from unittest.mock import patch, MagicMock
import client.auth as auth
import client.client_logic as client_logic
import client.location_utils as location_utils

class TestCFS(unittest.TestCase):
    # ---- AUTH ----
    def test_auth_fail(self):
        self.assertFalse(auth.authenticate("akshya", "wrong"))

    def test_auth_ok(self):
        self.assertTrue(auth.authenticate("akshya", "1234"))

    # ---- LOCATION UTILS ----
    def test_within_range_true(self):
        self.assertTrue(location_utils.is_within_range("12.9716", "77.5946"))

    def test_within_range_false(self):
        self.assertFalse(location_utils.is_within_range("22.0", "88.0"))

    def test_within_range_invalid_input(self):
        self.assertFalse(location_utils.is_within_range("invalid_lat", "invalid_lon"))

    # ---- CLIENT LOGIC ----
    def test_send_post_success(self):
        with patch('client.location_utils.is_within_range', return_value=True):
            with patch('socket.socket') as mock_socket:
                instance = mock_socket.return_value
                instance.recv.return_value = "✅ Food posted successfully!".encode()
                response = client_logic.send_post("A", "Biryani", "2", "Main Office", "1 PM", "", "12.9716", "77.5946", "1234567890", "user001")
                self.assertIn("✅", response)

    def test_send_post_socket_error(self):
        with patch('client.location_utils.is_within_range', return_value=True):
            with patch('socket.socket.connect', side_effect=Exception("Connection failed")):
                response = client_logic.send_post("A", "Rice", "1", "Office", "12PM", "", "12", "77", "999", "u01")
                self.assertIn("Error: Connection failed", response)

    def test_send_show_socket_error(self):
        with patch('socket.socket.connect', side_effect=Exception("No server")):
            response = client_logic.send_show()
            self.assertIn("Error: No server", response)

    def test_send_order_socket_error(self):
        with patch('socket.socket.connect', side_effect=Exception("Order issue")):
            response = client_logic.send_order_request(1, "Me", "1234", "id01")
            self.assertIn("Error: Order issue", response)

    # ---- SERVER LOCATION VALIDATOR ----
    def test_location_validator_valid(self):
        from server.location_validator import is_valid_location
        self.assertTrue(is_valid_location("12.9716", "77.5946"))

    def test_location_validator_invalid_range(self):
        from server.location_validator import is_valid_location
        self.assertFalse(is_valid_location("999", "77.5946"))
        self.assertFalse(is_valid_location("12.9716", "-200"))

    def test_location_validator_non_numeric(self):
        from server.location_validator import is_valid_location
        self.assertFalse(is_valid_location("abc", "xyz"))

    # ---- SERVER MEMORY DB ----
    def test_memory_db_add_and_get(self):
        from server import memory_db
        memory_db.clear_all()
        data = {
            "name": "Deepak",
            "food": "Poha",
            "qty": "3"
        }
        memory_db.add_listing(data)
        listings = memory_db.get_listings()
        self.assertEqual(len(listings), 1)
        self.assertEqual(listings[0]["name"], "Deepak")
        self.assertFalse(listings[0]["ordered"])

    def test_memory_db_clear(self):
        from server import memory_db
        memory_db.add_listing({"name": "Test", "food": "Food", "qty": "1"})
        memory_db.clear_all()
        self.assertEqual(memory_db.get_listings(), [])

    # ---- SHARED MESSAGE FORMATTER ----
    def test_format_food_listing(self):
        from shared.message_formatter import format_food_listing
        sample = {
            "name": "Akshya",
            "food": "Idli",
            "qty": "5",
            "office": "Main Office",
            "time": "9:00 AM",
            "lat": "12.9716",
            "lon": "77.5946",
            "contact": "1234567890"
        }
        formatted = format_food_listing(sample)
        self.assertIn("Akshya offers Idli", formatted)
        self.assertIn("Main Office at 9:00 AM", formatted)

    def test_format_order_notification(self):
        from shared.message_formatter import format_order_notification
        item = {
            "name": "Deepak",
            "food": "Dosa"
        }
        message = format_order_notification(item, "Bhagya")
        self.assertIn("🔔 Bhagya ordered Dosa from Deepak", message)

if __name__ == "__main__":
    unittest.main()
