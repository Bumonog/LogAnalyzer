
def count_by_level(entries) -> dict[str, int]:
    """
    Подсчитывает количество записей для каждого
    уровня логирования.

    Параметры:
        entries (list) - список объектов LogEntry.

    Возвращает:
        dict - словарь с количеством записей по уровням.
    """

    # Создаём словарь со всеми поддерживаемыми уровнями.
    # Изначально количество записей каждого уровня равно нулю.
    level_statistics = {
        "TRACE": 0,
        "DEBUG": 0,
        "INFO": 0,
        "WARN": 0,
        "ERROR": 0,
        "CRITICAL": 0
    }

    # Перебираем все корректные записи.
    for entry in entries:

        # Увеличиваем счётчик соответствующего уровня.
        level_statistics[entry.level] += 1

    # Возвращаем полученную статистику.
    return level_statistics



def count_by_module(entries) -> dict[str, int]:
    """
    Подсчитывает количество записей для каждого модуля.

    Параметры:
        entries (list) - список объектов LogEntry.

    Возвращает:
        dict - словарь с количеством записей по модулям.
    """

    # Создаём пустой словарь для хранения статистики.
    module_statistics = {}

    # Перебираем все корректные записи.
    for entry in entries:

        # Получаем название модуля.
        module = entry.module

        # Если модуль ещё отсутствует в словаре,
        # добавляем его со значением 0.
        if module not in module_statistics:
            module_statistics[module] = 0

        # Увеличиваем количество записей данного модуля.
        module_statistics[module] += 1

    # Возвращаем полученную статистику.
    return module_statistics



def calculate_statistics(entries, invalid_lines):
    """
    Рассчитывает общую статистику по лог-файлу.

    Параметры:
        entries (list) - список корректных объектов LogEntry;
        invalid_lines (list) - список некорректных строк.

    Возвращает:
        dict - словарь со всей статистикой.
    """

    # Подсчитываем количество корректных записей.
    valid_count = len(entries)

    # Подсчитываем количество некорректных строк.
    invalid_count = len(invalid_lines)

    # Рассчитываем общее количество обработанных строк.
    total_count = valid_count + invalid_count

    # Получаем статистику по уровням логирования.
    level_statistics = count_by_level(entries)

    # Получаем статистику по модулям.
    module_statistics = count_by_module(entries)

    # Получаем количество ошибок и критических событий.
    error_count = (
        level_statistics["ERROR"] +
        level_statistics["CRITICAL"]
    )

    # Рассчитываем процент ошибок.
    # Если корректных записей нет, процент равен нулю.
    if valid_count > 0:
        error_percentage = round(
            error_count / valid_count * 100, 2
        )
    else:
        error_percentage = 0

    # Определяем временной диапазон анализа.
    if valid_count > 0:

        # Получаем список временных отметок.
        timestamps = []

        for entry in entries:
            timestamps.append(entry.timestamp)

        # Определяем самую раннюю и позднюю отметки.
        first_event = min(timestamps)
        last_event = max(timestamps)

    else:
        # Если записей нет, временной диапазон отсутствует.
        first_event = None
        last_event = None

    # Собираем все показатели в один словарь.
    statistics = {
        "total_records": total_count,
        "valid_records": valid_count,
        "invalid_records": invalid_count,
        "level_statistics": level_statistics,
        "module_statistics": module_statistics,
        "error_count": error_count,
        "error_percentage": error_percentage,
        "first_event": first_event,
        "last_event": last_event
    }

    # Возвращаем итоговую статистику.
    return statistics
