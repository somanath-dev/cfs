# server/memory_db.py

# In-memory store
food_listings = []
orders = []

def add_food_item(item):
    """
    Add a food listing to the in-memory list.
    Limit listings to the latest 6.
    Includes provider's contact and ID.
    """
    if len(food_listings) >= 6:
        food_listings.pop(0)  # remove oldest item

    # Add tracking info fields
    item['ordered'] = False
    item['receiver'] = None
    item['receiver_contact'] = None
    item['receiver_id'] = None
    food_listings.append(item)

def get_all_items():
    """
    Return a copy of all food listings
    """
    return food_listings.copy()

def mark_ordered(index, receiver_name, receiver_contact, receiver_id):
    """
    Marks the given food listing as ordered by the receiver.
    Stores receiver name, contact, and unique ID.
    Returns confirmation message.
    """
    if 0 <= index < len(food_listings):
        item = food_listings[index]
        if item['ordered']:
            return f"{item['food']} is already ordered by someone else."

        item['ordered'] = True
        item['receiver'] = receiver_name
        item['receiver_contact'] = receiver_contact
        item['receiver_id'] = receiver_id

        orders.append(item)

        return (
            f"✅ Order placed!\n\n"
            f"👨‍🍳 Provider: {item['name']}\n"
            f"📞 Provider Contact: {item.get('contact', 'N/A')}\n"
            f"🆔 Provider ID: {item.get('id', 'N/A')}\n\n"
            f"🙋‍♂️ You (Receiver): {receiver_name}\n"
            f"📞 Your Contact: {receiver_contact}\n"
            f"🆔 Your ID: {receiver_id}"
        )
    else:
        return "❌ Invalid listing number."

def get_orders():
    """
    Return a list of all placed orders
    """
    return orders.copy()
