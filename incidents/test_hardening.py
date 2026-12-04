
import secrets

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.test import TestCase


class CryptographicSecurityTests(TestCase):

    def test_password_is_hashed_and_verifiable(self):
        User = get_user_model()

        password = secrets.token_urlsafe(32)

        user = User.objects.create_user(
            username="crypto_test_user",
            password=password,
        )

        user.refresh_from_db()

        self.assertNotEqual(user.password, password)

        self.assertTrue(user.check_password(password))

        self.assertFalse(
            user.check_password(secrets.token_urlsafe(32))
        )

        hasher = identify_hasher(user.password)

        self.assertIn(
            hasher.algorithm,
            {
                "pbkdf2_sha256",
                "pbkdf2_sha1",
                "argon2",
                "bcrypt_sha256",
                "scrypt",
            },
        )

    def test_identical_passwords_have_distinct_hashes(self):
        User = get_user_model()

        password = secrets.token_urlsafe(32)

        user_one = User.objects.create_user(
            username="crypto_user_one",
            password=password,
        )

        user_two = User.objects.create_user(
            username="crypto_user_two",
            password=password,
        )

        user_one.refresh_from_db()
        user_two.refresh_from_db()

        self.assertNotEqual(
            user_one.password,
            user_two.password,
        )

        self.assertTrue(user_one.check_password(password))
        self.assertTrue(user_two.check_password(password))
