import json
import csv

from report_generator import (
    generate_txt_report,
    generate_json_report,
    generate_csv_report,
)


# Подготавливаем пример статистики для тестирования.
def create_test_statistics():
    return {
        "total_records": 5,
        "valid_records": 4,
        "invalid_records": 1,
        "level_statistics": {
            "TRACE": 0,
            "DEBUG": 1,
            "INFO": 1,
            "WARN": 0,
            "ERROR": 1,
            "CRITICAL": 1,
        },
        "module_statistics": {"auth": 2, "database": 2},
        "error_count": 2,
        "error_percentage": 50.0,
        "first_event": "2026-12-01 09:00:00",
        "last_event": "2026-12-01 09:10:00",
    }


def test_generate_txt_report(tmp_path):
    statistics = create_test_statistics()
    file_path = tmp_path / "report.txt"

    generate_txt_report(statistics, file_path)

    # Проверяем, что файл был создан.
    assert file_path.exists()

    # Читаем содержимое отчёта.
    content = file_path.read_text(encoding="utf-8")

    # Проверяем наличие основных показателей.
    assert "Total records: 5" in content
    assert "Valid records: 4" in content
    assert "Error count: 2" in content
    assert "auth: 2" in content


def test_generate_json_report(tmp_path):
    statistics = create_test_statistics()
    file_path = tmp_path / "report.json"

    generate_json_report(statistics, file_path)

    assert file_path.exists()

    # Загружаем JSON обратно в Python-словарь.
    with open(file_path, "r", encoding="utf-8") as file:
        loaded_statistics = json.load(file)

    # Проверяем, что данные сохранились правильно.
    assert loaded_statistics == statistics


def test_generate_csv_report(tmp_path):
    statistics = create_test_statistics()
    file_path = tmp_path / "report.csv"

    generate_csv_report(statistics, file_path)

    assert file_path.exists()

    # Читаем строки CSV-файла.
    with open(file_path, "r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    # Проверяем заголовок и несколько значений.
    assert rows[0] == ["Metric", "Value"]
    assert ["Total records", "5"] in rows
    assert ["Error count", "2"] in rows
    assert ["auth", "2"] in rows
