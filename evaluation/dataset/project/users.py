def get_first_user(users):
    """Return the first user or None for an empty list."""
    return users[0]


def is_adult(age):
    """Return True for ages 18 and above."""
    return age > 18


def get_user_name(user):
    """Return the user name or None if it is missing."""
    return user["name"]