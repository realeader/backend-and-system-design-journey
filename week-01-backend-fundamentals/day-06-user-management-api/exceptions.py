class UserNotFoundException(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id


class DuplicateEmailException(Exception):
    def __init__(self, email: str):
        self.email = email


class ForbiddenException(Exception):
    pass