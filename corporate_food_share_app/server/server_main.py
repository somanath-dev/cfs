import socket
import threading
import json
from datetime import datetime
 
HOST = '192.168.0.43'  # Server IP
PORT = 5000
 
food_listings = []
clients = []  # (conn, addr)
 
 
def broadcast_to_providers(message):
    for conn, addr in clients:
        try:
            conn.sendall(message.encode())
        except:
            continue
 
 
def handle_client(conn, addr):
    print(f"[+] New connection from {addr}")
    clients.append((conn, addr))
 
    try:
        while True:
            data = conn.recv(4096).decode()
            if not data:
                break
 
            try:
                if data.strip() == "LISTENER":
                    print(f"[🔔 Listener connected from {addr}]")
                    while True:
                        pass  # Keep alive
                    return
 
                msg = json.loads(data)
                command = msg.get("command")
 
                if command == "POST":
                    food = msg.get("data")
 
                    required_keys = [
                        "name", "food", "qty", "office", "time", "notes",
                        "lat", "lon", "contact", "provider_id"
                    ]
                    missing = [key for key in required_keys if key not in food]
                    if missing:
                        conn.sendall(f"❌ Missing fields: {', '.join(missing)}".encode())
                        continue
 
                    food['ordered'] = False
                    food['receiver'] = None
                    food['receiver_contact'] = None
                    food['receiver_id'] = None
                    food['posted_at'] = datetime.now().isoformat()
                    food_listings.append(food)
 
                    print(f"[POSTED] {food['food']} from {food['name']} (ID: {food['provider_id']})")
                    conn.sendall("✅ Food posted successfully!".encode())
 
                elif command == "SHOW":
                    if not food_listings:
                        conn.sendall("No food listings available.".encode())
                    else:
                        response = "\n\n".join([
                            f"{i+1}. {f['name']} (ID: {f['provider_id']}) offers {f['food']} (Qty: {f['qty']})"
                            f"\n    📍 {f['office']} at {f['time']}, Location: ({f['lat']}, {f['lon']})"
                            f"\n    📞 {f['contact']} | Status: {'[ORDERED]' if f['ordered'] else '[AVAILABLE]'}"
                            for i, f in enumerate(food_listings)
                        ])
                        conn.sendall(response.encode())
 
                elif command == "ORDER":
                    listing_no = msg.get("listing_no")
                    receiver = msg.get("receiver")
                    receiver_contact = msg.get("receiver_contact")
                    receiver_id = msg.get("receiver_id")
 
                    if not all([receiver, receiver_contact, receiver_id]):
                        conn.sendall("❌ Missing receiver details".encode())
                        continue
 
                    if not isinstance(listing_no, int) or listing_no < 1 or listing_no > len(food_listings):
                        conn.sendall("❌ Invalid listing number".encode())
                    else:
                        item = food_listings[listing_no - 1]
 
                        # ✅ Prevent Self-Ordering Logic Here
                        if item['provider_id'] == receiver_id:
                            conn.sendall("❌ You cannot order your own listing.".encode())
                            continue
 
                        if item['ordered']:
                            conn.sendall("❗ Already ordered by someone else.".encode())
                        else:
                            item['ordered'] = True
                            item['receiver'] = receiver
                            item['receiver_contact'] = receiver_contact
                            item['receiver_id'] = receiver_id
 
                            response = {
                                "status": "success",
                                "message": f"✅ Order placed for {item['food']} from {item['name']}",
                                "provider_name": item['name'],
                                "provider_id": item['provider_id'],
                                "provider_contact": item['contact']
                            }
 
                            conn.sendall(json.dumps(response).encode())
 
                            notify_msg = (
                                f"🔔 Notification:\n"
                                f"{receiver} (📞 {receiver_contact}, ID: {receiver_id}) "
                                f"ordered {item['food']} from {item['name']} at {item['time']}"
                            )
                            broadcast_to_providers(notify_msg)
 
                else:
                    conn.sendall("❓ Unknown command".encode())
 
            except json.JSONDecodeError:
                conn.sendall("❌ Invalid JSON received".encode())
 
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        print(f"[-] Disconnected: {addr}")
        if (conn, addr) in clients:
            clients.remove((conn, addr))
        conn.close()
 
 
# Main server entry point
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[🚀 SERVER RUNNING] Listening on {HOST}:{PORT}")
 
    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("[❌ SHUTDOWN] Server is shutting down.")
    finally:
        server.close()
 
 
if __name__ == "__main__":
    start_server()