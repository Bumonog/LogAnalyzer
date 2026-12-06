from log_entry import LogEntry

from log_analyzer import count_by_level, count_by_module, calculate_statistics


def create_test_entries():
    """
    Создаёт несколько тестовых записей
    для проверки анализатора.
    """

    entries = [
        LogEntry("2026-12-01 09:00:15", "INFO", "auth", "User logged in"),
        LogEntry("2026-12-01 09:01:15", "ERROR", "database", "Connection failed"),
        LogEntry("2026-12-01 09:02:15", "INFO", "auth", "User logged out"),
        LogEntry("2026-12-01 09:03:15", "CRITICAL", "system", "Application stopped"),
        LogEntry("2026-12-01 09:04:15", "DEBUG", "database", "Checking connection"),
    ]

    return entries


def test_count_by_level():
    """Проверяет подсчёт записей по уровням."""

    entries = create_test_entries()

    result = count_by_level(entries)

    assert result["INFO"] == 2
    assert result["ERROR"] == 1
    assert result["CRITICAL"] == 1
    assert result["DEBUG"] == 1
    assert result["TRACE"] == 0
    assert result["WARN"] == 0


def test_count_by_level_empty():
    """Проверяет подсчёт уровней для пустого списка."""

    result = count_by_level([])

    assert result["TRACE"] == 0
    assert result["DEBUG"] == 0
    assert result["INFO"] == 0
    assert result["WARN"] == 0
    assert result["ERROR"] == 0
    assert result["CRITICAL"] == 0


def test_count_by_module():
    """Проверяет подсчёт записей по модулям."""

    entries = create_test_entries()

    result = count_by_module(entries)

    assert result["auth"] == 2
    assert result["database"] == 2
    assert result["system"] == 1


def test_count_by_module_empty():
    """Проверяет работу с пустым списком записей."""

    result = count_by_module([])

    assert result == {}


def test_calculate_statistics():
    """Проверяет расчёт общей статистики."""

    entries = create_test_entries()

    invalid_lines = ["Invalid log entry"]

    result = calculate_statistics(entries, invalid_lines)

    assert result["total_records"] == 6
    assert result["valid_records"] == 5
    assert result["invalid_records"] == 1

    assert result["error_count"] == 2
    assert result["error_percentage"] == 40.0

    assert result["first_event"] == "2026-12-01 09:00:15"
    assert result["last_event"] == "2026-12-01 09:04:15"


def test_calculate_statistics_empty():
    """Проверяет расчёт статистики без записей."""

    result = calculate_statistics([], [])

    assert result["total_records"] == 0
    assert result["valid_records"] == 0
    assert result["invalid_records"] == 0

    assert result["error_count"] == 0
    assert result["error_percentage"] == 0

    assert result["first_event"] is None
    assert result["last_event"] is None

    assert result["module_statistics"] == {}


def test_calculate_statistics_only_invalid():
    """Проверяет обработку файла только с некорректными строками."""

    invalid_lines = ["Invalid line 1", "Invalid line 2", "Invalid line 3"]

    result = calculate_statistics([], invalid_lines)

    assert result["total_records"] == 3
    assert result["valid_records"] == 0
    assert result["invalid_records"] == 3

    assert result["error_percentage"] == 0
    assert result["first_event"] is None
    assert result["last_event"] is None
