import json
import csv


def generate_txt_report(statistics, file_path):
    """
    Сохраняет статистику анализа логов в текстовый файл.
    """

    # Открываем файл для записи в кодировке UTF-8.
    with open(file_path, "w", encoding="utf-8") as file:

        # Добавляем название отчёта.
        file.write("LOG ANALYSIS REPORT\n")
        file.write("===================\n\n")

        # Добавляем раздел с общей статистикой.
        file.write("GENERAL STATISTICS\n")
        file.write("------------------\n")

        # Записываем общее количество записей в лог-файле,
        # включая корректные и некорректные строки.
        file.write(f"Total records: {statistics['total_records']}\n")

        # Записываем количество строк, которые удалось успешно обработать.
        file.write(f"Valid records: {statistics['valid_records']}\n")

        # Записываем количество строк, которые не удалось обработать.
        file.write(f"Invalid records: {statistics['invalid_records']}\n")

        # Записываем общее количество ошибок двух уровней:
        # ERROR и CRITICAL.
        file.write(f"Error count: {statistics['error_count']}\n")

        # Записываем процент ошибок от общего количества корректных записей.
        file.write(f"Error percentage: {statistics['error_percentage']}%\n")

        file.write("\n")

        # Добавляем раздел со статистикой по уровням логирования.
        file.write("STATISTICS BY LEVEL\n")
        file.write("-------------------\n")

        # Для каждого уровня записываем его название и количество записей.
        # Например: INFO: 6, ERROR: 4.
        for level, count in statistics["level_statistics"].items():
            file.write(f"{level}: {count}\n")

        file.write("\n")

        # Добавляем раздел со статистикой по модулям приложения.
        file.write("STATISTICS BY MODULE\n")
        file.write("--------------------\n")

        # Для каждого модуля записываем его название
        # и количество записей, относящихся к нему.
        # Например: auth: 5, database: 5.
        for module, count in statistics["module_statistics"].items():
            file.write(f"{module}: {count}\n")

        file.write("\n")

        # Добавляем раздел с временными границами событий.
        file.write("TIME RANGE\n")
        file.write("----------\n")

        # Записываем время самого раннего события в лог-файле.
        file.write(f"First event: {statistics['first_event']}\n")

        # Записываем время самого позднего события в лог-файле.
        file.write(f"Last event: {statistics['last_event']}\n")


def generate_json_report(statistics, file_path):
    """
    Сохраняет статистику анализа логов в формате JSON.
    """

    # Открываем файл для записи в кодировке UTF-8.
    with open(file_path, "w", encoding="utf-8") as file:

        # Записываем весь словарь со статистикой в формате JSON.
        json.dump(statistics, file, indent=4, ensure_ascii=False)


def generate_csv_report(statistics, file_path):
    """
    Сохраняет статистику анализа логов в формате CSV.
    """

    # Открываем файл для записи.
    with open(file_path, "w", encoding="utf-8", newline="") as file:

        # Создаём объект для записи данных в формате CSV.
        writer = csv.writer(file)

        # Добавляем заголовки таблицы:
        # Metric — название показателя,
        # Value — значение этого показателя.
        writer.writerow(["Metric", "Value"])

        # Записываем общее количество строк в лог-файле,
        # включая корректные и некорректные записи.
        writer.writerow(["Total records", statistics["total_records"]])

        # Записываем количество успешно обработанных строк.
        writer.writerow(["Valid records", statistics["valid_records"]])

        # Записываем количество строк, которые не удалось обработать.
        writer.writerow(["Invalid records", statistics["invalid_records"]])

        # Записываем количество ошибок уровней ERROR и CRITICAL.
        writer.writerow(["Error count", statistics["error_count"]])

        # Записываем процент ошибок от общего количества корректных записей.
        writer.writerow(["Error percentage", statistics["error_percentage"]])

        # Добавляем пустую строку для визуального разделения разделов.
        writer.writerow([])

        # Добавляем заголовки раздела со статистикой по уровням логирования.
        writer.writerow(["Level statistics", "Count"])

        # Записываем название каждого уровня логирования
        # и количество записей с этим уровнем.
        for level, count in statistics["level_statistics"].items():
            writer.writerow([level, count])

        # Добавляем пустую строку для разделения разделов.
        writer.writerow([])

        # Добавляем заголовки раздела со статистикой по модулям.
        writer.writerow(["Module statistics", "Count"])

        # Записываем название каждого модуля
        # и количество записей, относящихся к нему.
        for module, count in statistics["module_statistics"].items():
            writer.writerow([module, count])

        # Добавляем время самого раннего события.
        writer.writerow(["First event", statistics["first_event"]])

        # Добавляем время самого позднего события.
        writer.writerow(["Last event", statistics["last_event"]])
