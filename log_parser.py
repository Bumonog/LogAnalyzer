from datetime import datetime

from log_entry import LogEntry


def normalize_level(level: str) -> str | None:
    """
    Приводит уровень логирования к единому формату.

    Разные обозначения одного уровня объединяются,
    чтобы статистика формировалась корректно.

    Параметры:
        level (str) - исходный уровень логирования.

    Возвращает:
        str или None - нормализованный уровень.
    """

    # Убираем лишние пробелы и приводим строку к верхнему регистру.
    level = level.strip().upper()

    # Словарь содержит соответствия входящих уровней
    # внутренним уровням программы.
    levels = {
        "TRACE": "TRACE",
        "DEBUG": "DEBUG",
        "INFO": "INFO",
        "INFORMATION": "INFO",
        "WARN": "WARN",
        "WARNING": "WARN",
        "ERROR": "ERROR",
        "ERR": "ERROR",
        "FATAL": "CRITICAL",
        "CRITICAL": "CRITICAL",
    }

    # Возвращаем нормализованный уровень.
    # Если такого уровня нет, возвращаем None.
    return levels.get(level)


def detect_delimiter(line: str) -> str | None:
    """
    Определяет разделитель полей в строке лог-файла.

    Поддерживаемые разделители:
        | , ; : и пробел.

    Параметры:
        line (str) - исходная строка лог-файла.

    Возвращает:
        str или None - найденный разделитель.
    """

    # Отделяем временную отметку от остальных данных.
    remaining = line[19:].strip()

    # Убираем начальный разделитель, если он присутствует.
    if remaining and remaining[0] in ["|", ",", ";", ":"]:
        remaining = remaining[1:].strip()

    # Список возможных разделителей.
    delimiters = ["|", ",", ";", ":"]

    # Проверяем каждый разделитель.
    for delimiter in delimiters:

        # Разделяем оставшуюся часть строки
        # максимум на три поля.
        parts = remaining.split(delimiter, 2)

        # Для правильного формата должно получиться
        # ровно три поля: LEVEL, MODULE и MESSAGE.
        if len(parts) == 3:

            # Проверяем, известен ли уровень логирования.
            level = normalize_level(parts[0])

            # Проверяем, что название модуля не пустое.
            module = parts[1].strip()

            if level is not None and module != "":
                return delimiter

    # Если специальные разделители не найдены,
    # пробуем формат с разделением по пробелам.
    parts = remaining.split(maxsplit=2)

    if len(parts) == 3:

        # Проверяем уровень логирования и название модуля.
        level = normalize_level(parts[0])
        module = parts[1].strip()

        if level is not None and module != "":
            return " "

    # Если ни один вариант не подошёл,
    # возвращаем None.
    return None


def parse_line(line: str) -> LogEntry | None:
    """
    Разбирает одну строку лог-файла.

    Проверяет дату, определяет разделитель,
    извлекает поля и создаёт объект LogEntry.

    Параметры:
        line (str) - строка лог-файла.

    Возвращает:
        LogEntry - объект с данными записи;
        None - если строка некорректная.
    """

    # Убираем символы переноса строки по краям.
    line = line.strip()

    # Проверяем, что строка содержит хотя бы
    # временную отметку и остальные данные.
    if len(line) < 19:
        return None

    # Первые 19 символов содержат дату и время.
    timestamp = line[:19]

    # Проверяем правильность формата даты.
    try:
        datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

    # Определяем разделитель оставшихся полей.
    delimiter = detect_delimiter(line)

    # Если разделитель не найден,
    # строка считается некорректной.
    if delimiter is None:
        return None

    # Получаем часть строки после временной отметки.
    remaining = line[19:].strip()

    # Убираем начальный разделитель, если он есть.
    if delimiter != " " and remaining.startswith(delimiter):
        remaining = remaining[1:].strip()

    # Разделяем строку на три поля.
    if delimiter == " ":
        parts = remaining.split(maxsplit=2)
    else:
        parts = remaining.split(delimiter, 2)

    # Проверяем количество полученных полей.
    if len(parts) != 3:
        return None

    # Извлекаем данные и убираем лишние пробелы.
    level = parts[0].strip()
    module = parts[1].strip()
    message = parts[2].strip()

    # Нормализуем уровень логирования.
    level = normalize_level(level)

    # Проверяем, что все поля заполнены.
    if level is None or module == "" or message == "":
        return None

    # Создаём и возвращаем объект записи.
    return LogEntry(timestamp, level, module, message)


def parse_file(file_path: str) -> tuple[list[LogEntry], list[str]]:
    """
    Читает лог-файл и разбирает все его строки.

    Корректные записи преобразуются в объекты LogEntry.
    Некорректные строки сохраняются отдельно.

    Параметры:
        file_path (str) - путь к лог-файлу.

    Возвращает:
        tuple: список объектов LogEntry и список
        некорректных строк.
    """

    # Список для хранения корректных записей.
    entries = []

    # Список для хранения некорректных строк.
    invalid_lines = []

    # Открываем файл для чтения в кодировке UTF-8.
    # Если файл не существует или недоступен,
    # исключение будет передано вызывающему коду.
    with open(file_path, "r", encoding="utf-8") as file:

        # Последовательно читаем строки файла.
        for line in file:

            # Пытаемся разобрать текущую строку.
            entry = parse_line(line)

            # Если получен объект LogEntry,
            # добавляем его в список корректных записей.
            if entry is not None:
                entries.append(entry)

            # Если получен None, сохраняем исходную строку.
            else:
                invalid_lines.append(line.rstrip("\n"))

    # Возвращаем оба списка.
    return entries, invalid_lines
