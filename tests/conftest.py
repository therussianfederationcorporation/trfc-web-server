"""Shared pytest configuration: environment must be set before importing the app."""

from __future__ import annotations

import os

os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-key-at-least-32-chars-long!")
os.environ.setdefault("MONGODB_DATABASE", "trfc_test")
os.environ.setdefault("MONGODB_URL", "mongodb://127.0.0.1:27017")
