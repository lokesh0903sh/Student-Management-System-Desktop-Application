"""
Password hashing service.

Phase 54: bcrypt password hashing and verification — never store plaintext passwords.
"""

import bcrypt

BCRYPT_PREFIX = "$2"


class PasswordService:
    """Hash and verify passwords using bcrypt."""

    @staticmethod
    def hash_password(plain_password):
        """Return a bcrypt hash for a plaintext password."""
        if plain_password is None:
            plain_password = ""
        password_bytes = str(plain_password).encode("utf-8")
        hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
        return hashed.decode("utf-8")

    @staticmethod
    def is_bcrypt_hash(value):
        """Return True if the stored value looks like a bcrypt hash."""
        if not value:
            return False
        return str(value).startswith(BCRYPT_PREFIX)

    @staticmethod
    def verify_password(plain_password, stored_hash):
        """
        Verify a plaintext password against a bcrypt hash.

        Plaintext comparison is supported only for one-time migration of legacy rows.
        """
        if stored_hash is None:
            return False

        stored_value = str(stored_hash)
        password_bytes = str(plain_password or "").encode("utf-8")

        if PasswordService.is_bcrypt_hash(stored_value):
            try:
                return bcrypt.checkpw(
                    password_bytes,
                    stored_value.encode("utf-8"),
                )
            except ValueError:
                return False

        return stored_value == str(plain_password or "")

    def migrate_plaintext_passwords(self, user_repository):
        """
        Upgrade legacy plaintext passwords in the database to bcrypt hashes.

        Returns:
            int: Number of user passwords migrated.
        """
        users = user_repository.find_all_credentials()
        migrated_count = 0

        for user in users:
            if self.is_bcrypt_hash(user.password):
                continue
            hashed_password = self.hash_password(user.password)
            user_repository.update_password(user.id, hashed_password)
            migrated_count += 1

        return migrated_count
