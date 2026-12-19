import main


def test_main_creates_reports(tmp_path, monkeypatch):
    # Создаём временную папку для тестового лог-файла.
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    # Создаём тестовый лог-файл с двумя записями.
    log_file = data_dir / "sample.log"

    log_file.write_text(
        "2026-12-01 09:00:00 INFO auth User logged in\n"
        "2026-12-01 09:01:00 ERROR database Connection failed\n",
        encoding="utf-8",
    )

    # Подготавливаем ответы пользователя:
    # 1 — выбрать анализ файла;
    # путь — указать тестовый лог-файл;
    # 4 — сохранить все отчёты;
    # 0 — завершить программу.
    user_inputs = iter(["1", str(log_file), "4", "", "0"])

    # Подменяем input(), чтобы тест мог автоматически
    # передавать программе подготовленные ответы.
    monkeypatch.setattr("builtins.input", lambda prompt="": next(user_inputs))

    # Переключаем рабочую папку на временную директорию.
    monkeypatch.chdir(tmp_path)

    # Запускаем главную функцию программы.
    main.main()

    # Проверяем, что были созданы все три отчёта.
    assert (tmp_path / "reports" / "report.txt").exists()
    assert (tmp_path / "reports" / "report.json").exists()
    assert (tmp_path / "reports" / "report.csv").exists()
