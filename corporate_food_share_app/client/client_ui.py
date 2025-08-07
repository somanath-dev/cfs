
import sys
import os
import threading
import socket
from shared.config import SERVER_IP, SERVER_PORT
from PyQt5.QtCore import pyqtSignal, QObject
from client.auth import authenticate
from client.client_logic import send_post, send_show, send_order_request
from PyQt5.QtGui import QDoubleValidator
from PyQt5.QtWidgets import (
    QApplication, QWidget, QTabWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox
)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class Notifier(QObject):
    notify_signal = pyqtSignal(str)


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Corporate Food Share - Login")
        self.setGeometry(300, 300, 300, 150)

        layout = QFormLayout()
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)

        layout.addRow("Username:", self.username_input)
        layout.addRow("Password:", self.password_input)
        layout.addRow(self.login_button)
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if authenticate(username, password):
            self.hide()
            self.main_window = MainInterface(username)
            self.main_window.show()
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid credentials")


class MainInterface(QWidget):
    def __init__(self, username):
        super().__init__()
        self.notifier = Notifier()
        self.notifier.notify_signal.connect(self.show_notification)

        self.listener_thread = threading.Thread(target=self.listen_for_notifications, daemon=True)
        self.listener_thread.start()

        self.setWindowTitle(f"Welcome {username} - Corporate Food Share")
        self.setGeometry(200, 200, 600, 400)

        layout = QVBoxLayout()
        self.tabs = QTabWidget()

        self.post_tab = self.create_post_tab()
        self.view_tab = self.create_view_tab()

        self.tabs.addTab(self.post_tab, "Provide Food")
        self.tabs.addTab(self.view_tab, "Order Food")

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def create_post_tab(self):
        widget = QWidget()
        form = QFormLayout()

        self.name = QLineEdit()
        self.food = QLineEdit()
        self.qty = QLineEdit()
        self.office = QLineEdit()
        self.time = QLineEdit()
        self.notes = QLineEdit()
        self.lat = QLineEdit()
        self.lon = QLineEdit()
                # Validator to only allow decimal values
        lat_validator = QDoubleValidator(-90.0, 90.0, 6)
        lat_validator.setNotation(QDoubleValidator.StandardNotation)

        lon_validator = QDoubleValidator(-180.0, 180.0, 6)
        lon_validator.setNotation(QDoubleValidator.StandardNotation)

        self.lat.setValidator(lat_validator)
        self.lon.setValidator(lon_validator)

        self.contact = QLineEdit()
        self.provider_id = QLineEdit()

        post_btn = QPushButton("Post Food")
        post_btn.clicked.connect(self.post_food)

        form.addRow("Name:", self.name)
        form.addRow("Food:", self.food)
        form.addRow("Quantity:", self.qty)
        form.addRow("Office:", self.office)
        form.addRow("Time:", self.time)
        form.addRow("Notes:", self.notes)
        form.addRow("Latitude:", self.lat)
        form.addRow("Longitude:", self.lon)
        form.addRow("Contact No:", self.contact)
        form.addRow("Provider ID:", self.provider_id)
        form.addRow(post_btn)

        widget.setLayout(form)
        return widget

    def create_view_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)

        self.order_input = QLineEdit()
        self.order_input.setPlaceholderText("Enter listing number to order")

        order_btn = QPushButton("Order")
        order_btn.clicked.connect(self.order_food)

        refresh_btn = QPushButton("Refresh Food Listings")
        refresh_btn.clicked.connect(self.refresh_listings)

        layout.addWidget(refresh_btn)
        layout.addWidget(self.result_box)
        layout.addWidget(QLabel("Select Listing No:"))
        layout.addWidget(self.order_input)
        layout.addWidget(order_btn)

        widget.setLayout(layout)
        return widget

    def post_food(self):
        try:
            lat_text = self.lat.text().strip()
            lon_text = self.lon.text().strip()

            if not lat_text or not lon_text:
                raise ValueError("Latitude or Longitude field is empty")

            lat = float(lat_text)
            lon = float(lon_text)
            print("Lat:", self.lat.text())
            print("Lon:", self.lon.text())
            print("Parsed Lat:", float(self.lat.text().strip()))
            print("Parsed Lon:", float(self.lon.text().strip()))

            response = send_post(
                self.name.text(),
                self.food.text(),
                self.qty.text(),
                self.office.text(),
                self.time.text(),
                self.notes.text(),
                lat,
                lon,
                self.contact.text(),      # ✅ Now contact goes to correct param
                self.provider_id.text()
            )
            QMessageBox.information(self, "Post Result", response)
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Latitude and Longitude must be valid numbers (e.g., 12.9334)")


    def refresh_listings(self):
        data = send_show()
        self.result_box.clear()

        for line in data.strip().split("\n\n"):
            if not line.strip():
                continue

            food_text = line.strip()
            order_btn = QPushButton("Order This")
            order_btn.clicked.connect(lambda checked, text=food_text: self.order_food(text))

            self.result_box.append(food_text)
            self.result_box.append("")  # Spacer

    def order_food(self):
        listing_no = self.order_input.text()
        if not listing_no.isdigit():
            QMessageBox.warning(self, "Error", "Please enter a valid number.")
            return

        # Send request to server
        from client.client_logic import send_order_request
        receiver_name = self.name.text()
        receiver_contact = self.contact.text()
        receiver_id = self.provider_id.text()

        response = send_order_request(int(listing_no), receiver_name, receiver_contact, receiver_id)

        QMessageBox.information(self, "Order Result", response)

    def listen_for_notifications(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((SERVER_IP, SERVER_PORT))

            # Identify as listener-only client (optional, or use any handshake logic)
            s.sendall("LISTENER".encode())

            while True:
                msg = s.recv(4096).decode()
                if msg.startswith("🔔 Notification"):
                    self.notifier.notify_signal.emit(msg)

        except Exception as e:
            print(f"[!] Listener error: {str(e)}")

    def show_notification(self, msg):
        QMessageBox.information(self, "Order Notification", msg)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec())
