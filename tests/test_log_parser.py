
from log_parser import (
    normalize_level,
    detect_delimiter,
    parse_line,
    parse_file
)


def test_normalize_level():
    """Проверяет нормализацию уровней логирования."""

    assert normalize_level("TRACE") == "TRACE"
    assert normalize_level("DEBUG") == "DEBUG"
    assert normalize_level("INFO") == "INFO"
    assert normalize_level("INFORMATION") == "INFO"
    assert normalize_level("WARN") == "WARN"
    assert normalize_level("WARNING") == "WARN"
    assert normalize_level("ERROR") == "ERROR"
    assert normalize_level("ERR") == "ERROR"
    assert normalize_level("FATAL") == "CRITICAL"
    assert normalize_level("CRITICAL") == "CRITICAL"

    # Неизвестный уровень должен возвращать None.
    assert normalize_level("UNKNOWN") is None


def test_detect_pipe_delimiter():
    """Проверяет определение вертикальной черты."""

    line = (
        "2026-12-01 09:00:15 | INFO | auth | "
        "User logged in"
    )

    assert detect_delimiter(line) == "|"


def test_detect_comma_delimiter():
    """Проверяет определение запятой."""

    line = (
        "2026-12-01 09:00:15, INFO, auth, "
        "User logged in"
    )

    assert detect_delimiter(line) == ","


def test_detect_semicolon_delimiter():
    """Проверяет определение точки с запятой."""

    line = (
        "2026-12-01 09:00:15; INFO; auth; "
        "User logged in"
    )

    assert detect_delimiter(line) == ";"


def test_detect_colon_delimiter():
    """Проверяет определение двоеточия."""

    line = (
        "2026-12-01 09:00:15 : INFO : auth : "
        "User logged in"
    )

    assert detect_delimiter(line) == ":"


def test_detect_space_delimiter():
    """Проверяет определение пробела."""

    line = (
        "2026-12-01 09:00:15 INFO auth "
        "User logged in"
    )

    assert detect_delimiter(line) == " "


def test_parse_line():
    """Проверяет разбор корректной строки."""

    line = (
        "2026-12-01 09:00:15 | INFO | auth | "
        "User successfully logged in"
    )

    entry = parse_line(line)

    assert entry is not None
    assert entry.timestamp == "2026-12-01 09:00:15"
    assert entry.level == "INFO"
    assert entry.module == "auth"
    assert entry.message == "User successfully logged in"


def test_parse_line_with_different_levels():
    """Проверяет нормализацию при разборе строки."""

    line = (
        "2026-12-01 09:00:15 | INFORMATION | auth | "
        "User logged in"
    )

    entry = parse_line(line)

    assert entry is not None
    assert entry.level == "INFO"


def test_parse_line_with_delimiter_in_message():
    """Проверяет сохранение разделителей внутри сообщения."""

    line = (
        "2026-12-01 09:00:15 | INFO | auth | "
        "User logged in | successfully"
    )

    entry = parse_line(line)

    assert entry is not None
    assert entry.message == "User logged in | successfully"


def test_parse_line_with_invalid_date():
    """Проверяет обработку неправильной даты."""

    line = (
        "2026-15-40 09:00:15 | INFO | auth | "
        "User logged in"
    )

    assert parse_line(line) is None


def test_parse_line_with_unknown_level():
    """Проверяет обработку неизвестного уровня."""

    line = (
        "2026-12-01 09:00:15 | UNKNOWN | auth | "
        "User logged in"
    )

    assert parse_line(line) is None


def test_parse_line_with_missing_field():
    """Проверяет обработку строки без сообщения."""

    line = "2026-12-01 09:00:15 | INFO | auth |"

    assert parse_line(line) is None


def test_parse_empty_line():
    """Проверяет обработку пустой строки."""

    assert parse_line("") is None


def test_parse_file(tmp_path):
    """Проверяет чтение лог-файла."""

    # Создаём временный файл для тестирования.
    file_path = tmp_path / "test.log"

    # Записываем две корректные и одну некорректную строку.
    file_path.write_text(
        "2026-12-01 09:00:15 | INFO | auth | Login\n"
        "2026-12-01 09:01:15, ERROR, database, Failed\n"
        "Invalid log entry\n",
        encoding="utf-8"
    )

    # Запускаем парсер.
    entries, invalid_lines = parse_file(file_path)

    assert len(entries) == 2
    assert len(invalid_lines) == 1

    assert entries[0].level == "INFO"
    assert entries[1].level == "ERROR"


def test_parse_empty_file(tmp_path):
    """Проверяет чтение пустого файла."""

    file_path = tmp_path / "empty.log"

    # Создаём пустой файл.
    file_path.write_text("", encoding="utf-8")

    entries, invalid_lines = parse_file(file_path)

    assert entries == []
    assert invalid_lines == []
