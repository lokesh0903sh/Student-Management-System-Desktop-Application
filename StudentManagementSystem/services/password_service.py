"""
Password hashing service.

Phase 54: bcrypt password hashing and verification — never store plaintext passwords.
"""

import bcrypt

BCRYPT_PREFIX = "$2"


def hash_password(plain_password):
    """Hash a plaintext password for secure storage."""
    if plain_password is None:
        plain_password = ""
    password_bytes = str(plain_password).encode("utf-8")
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password, stored_password):
    """Return True when the plaintext password matches the stored bcrypt hash."""
    if not stored_password:
        return False

    if not is_password_hashed(stored_password):
        return str(plain_password) == str(stored_password)

    try:
        return bcrypt.checkpw(
            str(plain_password).encode("utf-8"),
            str(stored_password).encode("utf-8"),
        )
    except ValueError:
        return False


def is_password_hashed(stored_password):
    """Return True if the stored value looks like a bcrypt hash."""
    return str(stored_password or "").startswith(BCRYPT_PREFIX)


def migrate_stored_passwords(user_repository):
    """
    Upgrade legacy plaintext passwords to bcrypt hashes in the database.

    Safe to run on every startup — already-hashed passwords are skipped.
    """
    users = user_repository.find_all()
    migrated_count = 0

    for user in users:
        if is_password_hashed(user.password):
            continue
        hashed_password = hash_password(user.password)
        user_repository.update_password(user.id, hashed_password)
        migrated_count += 1

    return migrated_count
