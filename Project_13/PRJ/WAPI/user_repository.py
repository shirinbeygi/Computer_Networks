from WAPI.models import User


class UserRepository:
    # every SQL command about the Users table lives here

    def __init__(self, database):
        self._db = database

    def create_table(self):
        self._db.execute("""
            CREATE TABLE IF NOT EXISTS Users
            (
                ID           INTEGER PRIMARY KEY,
                Username     TEXT NOT NULL UNIQUE,
                Password     TEXT NOT NULL,
                RegisterDate TEXT DEFAULT CURRENT_TIMESTAMP
            )""")

    def add_user(self, username, password_hash):
        # usernames are always saved in lowercase
        # OR IGNORE: running create_db.py twice won't crash
        self._db.execute(
            "INSERT OR IGNORE INTO Users (Username, Password) VALUES (?, ?)",
            (username.lower(), password_hash))

    def find_by_credentials(self, username, password_hash):
        # returns a User, or None if the pair doesn't exist
        # the ? marks keep user input out of the SQL text
        row = self._db.fetch_one(
            "SELECT ID, Username FROM Users WHERE Username = ? AND Password = ?",
            (username.lower(), password_hash))
        if row is None:
            return None
        return User(row[0], row[1])
