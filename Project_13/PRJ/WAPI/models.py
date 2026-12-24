class User:
    # what we know about a logged-in user (no password here on purpose)
    def __init__(self, id, username):
        self.ID = id
        self.Username = username
