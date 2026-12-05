import logging
import pytest
from app.logs import configure, DiagnosticFormatter


def test_configuration(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    logger = configure()
    assert len(configure().handlers) == 1
    assert not logger.isEnabledFor(logging.INFO)
    assert logger.isEnabledFor(logging.WARNING)
    monkeypatch.setenv("LOG_LEVEL", "typo")
    with pytest.raises(ValueError, match="LOG_LEVEL"):
        configure()


def test_exception_message_is_hidden():
    try:
        raise ValueError("private-row-marker")
    except ValueError as exc:
        rendered = DiagnosticFormatter().formatException(
            (type(exc), exc, exc.__traceback__)
        )
    assert "test_exception_message_is_hidden" in rendered
    assert "ValueError: private-row-marker" not in rendered
