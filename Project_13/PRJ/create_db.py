from pathlib import Path

from WAPI.database import Database
from WAPI.security import PasswordHasher
from WAPI.user_repository import UserRepository

# users.db is created next to manage.py
repo = UserRepository(Database(Path(__file__).resolve().parent / "users.db"))
repo.create_table()

# two test users: (username, password)
for username, password in [("admin", "1234"), ("shirin", "abcd")]:
    repo.add_user(username, PasswordHasher.hash(password))

print("users.db is ready")
