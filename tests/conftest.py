"""Test configuration and fixtures."""
import os
os.environ["LLM_PROVIDER"] = "mock"

from app import create_app
from app.extensions import db


def create_test_app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
    return app