# 🍱 Corporate Food Share App

A LAN-based Python application that allows office employees to share surplus home-cooked food within a 500m office range.

---

## 🚀 Features

- Login and basic authentication
- Two interfaces:
  - Food Provider (list items)
  - Food Taker (view/order items)
- LAN-based socket communication (no internet required)
- Location verification using Geopy
- GUI built with PyQt6
- In-memory data (no database)

---

## 🗂️ Folder Structure

```bash
corporate_food_share_app/
├── client/             # Client-side logic and UI
├── server/             # Server-side socket handler and memory store
├── shared/             # Config, formatter, and reusable utilities
├── assets/             # (Optional) icons and images
├── test/               # Unit tests (optional)
├── main.py             # Entry point
└── README.md
