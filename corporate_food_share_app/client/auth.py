USER_CREDENTIALS = {
    "akshya": "1234",
    "deepak": "password",
    "bhagya": "admin",
}

def authenticate(username, password):
    print(f"Trying to login with {username}:{password}")
    return USER_CREDENTIALS.get(username) == password


"""def authenticate(username, password):
    return USER_CREDENTIALS.get(username) == password"""
