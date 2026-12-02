"""Authentication, environment validation, and user isolation tests."""

import os
import tempfile
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, settings
from app.database.database import Base, get_db
from app.main import app


class AuthAndIsolationTests(unittest.TestCase):
    """Verify registration, login, token checks, and per-user data isolation."""

    # Create an isolated temporary SQLite database before running tests
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.db_path = os.path.join(cls.temp_dir.name, "test_zentora.db")
        cls.engine = create_engine(
            f"sqlite:///{cls.db_path}",
            connect_args={"check_same_thread": False},
        )
        cls.TestingSessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=cls.engine,
        )
        Base.metadata.create_all(bind=cls.engine)

        # Ensure runtime settings contain a strong test secret
        settings.JWT_SECRET_KEY = "unit-test-secret-key-with-more-than-32-characters"
        settings.JWT_ALGORITHM = "HS256"
        settings.ACCESS_TOKEN_EXPIRE_MINUTES = 60
        settings.CORS_ORIGINS = "http://localhost:5173"

        # Override FastAPI database dependency to use the temporary database
        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

    # Clean up temporary database and overrides after tests finish
    @classmethod
    def tearDownClass(cls) -> None:
        app.dependency_overrides.clear()
        cls.engine.dispose()
        cls.temp_dir.cleanup()

    # Helper to register and sign in a test user
    def _signup_and_login(self, username: str, email: str, password: str) -> dict:
        signup_res = self.client.post(
            "/api/auth/signup",
            json={"username": username, "email": email, "password": password},
        )
        self.assertEqual(signup_res.status_code, 201, signup_res.text)

        login_res = self.client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        self.assertEqual(login_res.status_code, 200, login_res.text)
        return login_res.json()

    # Reject placeholder or weak secrets and wildcard CORS in config validation
    def test_environment_validation_rejects_unsafe_defaults(self) -> None:
        unsafe_secret = Settings(
            JWT_SECRET_KEY="replace-with-a-secure-random-secret-at-least-32-chars",
            CORS_ORIGINS="http://localhost:5173",
        )
        with self.assertRaises(RuntimeError):
            unsafe_secret.validate_runtime_config()

        wildcard_cors = Settings(
            JWT_SECRET_KEY="a" * 40,
            CORS_ORIGINS="*",
        )
        with self.assertRaises(RuntimeError):
            wildcard_cors.validate_runtime_config()

    # Verify signup, login, /me, and password update flow
    def test_signup_login_me_and_change_password(self) -> None:
        auth_data = self._signup_and_login(
            "alice_dev",
            "Alice@Example.com",
            "StrongPass123!",
        )
        token = auth_data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Verify normalized email lookup works on login
        case_login = self.client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "StrongPass123!"},
        )
        self.assertEqual(case_login.status_code, 200)

        # Verify /me returns the authenticated user without password hash
        me_res = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me_res.status_code, 200)
        me_payload = me_res.json()
        self.assertEqual(me_payload["email"], "alice@example.com")
        self.assertNotIn("hashed_password", me_payload)

        # Verify missing bearer token is rejected
        unauth_res = self.client.get("/api/auth/me")
        self.assertEqual(unauth_res.status_code, 401)

        # Update password and verify login works only with new password
        change_res = self.client.post(
            "/api/auth/change-password",
            headers=headers,
            json={
                "old_password": "StrongPass123!",
                "new_password": "UpdatedPass456!",
            },
        )
        self.assertEqual(change_res.status_code, 200)

        old_login = self.client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "StrongPass123!"},
        )
        self.assertEqual(old_login.status_code, 401)

        new_login = self.client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "UpdatedPass456!"},
        )
        self.assertEqual(new_login.status_code, 200)

    # Verify users cannot access or delete another user's resources
    def test_per_user_data_isolation(self) -> None:
        user_a = self._signup_and_login("user_alpha", "alpha@example.com", "AlphaPass123!")
        user_b = self._signup_and_login("user_beta", "beta@example.com", "BetaPass123!")

        id_a = user_a["user"]["id"]
        id_b = user_b["user"]["id"]
        headers_a = {"Authorization": f"Bearer {user_a['access_token']}"}
        headers_b = {"Authorization": f"Bearer {user_b['access_token']}"}

        # User A can access own profile and settings
        self.assertEqual(self.client.get(f"/api/profile/{id_a}", headers=headers_a).status_code, 200)
        self.assertEqual(self.client.get(f"/api/settings/{id_a}", headers=headers_a).status_code, 200)

        # User A is blocked from reading User B's profile, settings, history, and files
        self.assertEqual(self.client.get(f"/api/profile/{id_b}", headers=headers_a).status_code, 403)
        self.assertEqual(self.client.get(f"/api/settings/{id_b}", headers=headers_a).status_code, 403)
        self.assertEqual(self.client.get(f"/api/history/{id_b}", headers=headers_a).status_code, 403)
        self.assertEqual(self.client.get(f"/api/chat/history/{id_b}", headers=headers_a).status_code, 403)
        self.assertEqual(self.client.get(f"/api/upload/{id_b}", headers=headers_a).status_code, 403)

        # Unauthenticated history access is blocked
        self.assertEqual(self.client.get(f"/api/history/{id_b}").status_code, 401)

        # User B cannot delete User A's non-owned file or chat
        self.assertEqual(self.client.delete("/api/upload/9999", headers=headers_b).status_code, 404)
        self.assertEqual(self.client.delete(f"/api/history/user/{id_a}", headers=headers_b).status_code, 403)


if __name__ == "__main__":
    unittest.main()
