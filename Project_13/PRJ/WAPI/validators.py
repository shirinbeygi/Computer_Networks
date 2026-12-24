import re


class ValidationError(Exception):
    # raised when the data from the client is not acceptable
    pass


class LoginValidator:
    # english letters, digits, _ and . only, 3 to 30 characters
    USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.]{3,30}$")
    PASSWORD_MIN = 4
    PASSWORD_MAX = 64
    # the password is inside the URL, so these characters would break it
    PASSWORD_FORBIDDEN = re.compile(r"[\s/\\?#%]")

    @classmethod
    def validate(cls, username, password):
        """Return (username, password) ready to use, or raise ValidationError.

        username -> trimmed and lowercase (not case sensitive)
        password -> returned as it is (case sensitive)
        """
        # both must be text
        if not isinstance(username, str) or not isinstance(password, str):
            raise ValidationError("Username and password must be text")

        # username
        username = username.strip()
        if username == "":
            raise ValidationError("Username is required")
        if not cls.USERNAME_PATTERN.match(username):
            raise ValidationError(
                "Username must be 3 to 30 characters: English letters, digits, _ or .")

        # password (we don't strip it, a space could be part of it)
        if password == "":
            raise ValidationError("Password is required")
        if not cls.PASSWORD_MIN <= len(password) <= cls.PASSWORD_MAX:
            raise ValidationError(
                f"Password must be {cls.PASSWORD_MIN} to {cls.PASSWORD_MAX} characters")
        if cls.PASSWORD_FORBIDDEN.search(password):
            raise ValidationError(
                "Password must not contain spaces or the characters / \\ ? # %")

        return username.lower(), password
