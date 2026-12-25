"""Telemetry first: it must be ready before app.main imports FastAPI (fernhollow/telemetry.py)."""

from fernhollow.telemetry import configure

configure()
