class AuthService:
    # the login logic: hash the password, then ask the repository

    def __init__(self, repository, hasher):
        self._repository = repository
        self._hasher = hasher

    def login(self, username, password):
        # returns the User if the login is correct, otherwise None
        return self._repository.find_by_credentials(
            username, self._hasher.hash(password))
