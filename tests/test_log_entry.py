from log_entry import LogEntry


def test_log_entry_creation():
    """Проверяет создание объекта LogEntry."""

    entry = LogEntry(
        "2026-12-01 09:00:15", "INFO", "auth", "User successfully logged in"
    )

    assert isinstance(entry, LogEntry)


def test_log_entry_timestamp():
    """Проверяет сохранение даты и времени."""

    entry = LogEntry(
        "2026-12-01 09:00:15", "INFO", "auth", "User successfully logged in"
    )

    assert entry.timestamp == "2026-12-01 09:00:15"


def test_log_entry_level():
    """Проверяет сохранение уровня логирования."""

    entry = LogEntry(
        "2026-12-01 09:00:15", "ERROR", "auth", "Invalid authentication token"
    )

    assert entry.level == "ERROR"


def test_log_entry_module():
    """Проверяет сохранение названия модуля."""

    entry = LogEntry(
        "2026-12-01 09:00:15", "INFO", "database", "Database connection established"
    )

    assert entry.module == "database"


def test_log_entry_message():
    """Проверяет сохранение текста сообщения."""

    entry = LogEntry(
        "2026-12-01 09:00:15", "INFO", "auth", "User successfully logged in"
    )

    assert entry.message == "User successfully logged in"
