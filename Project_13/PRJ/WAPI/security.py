import hashlib


class PasswordHasher:
    # we never store the real password, only its SHA-256 hash

    @staticmethod
    def hash(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
