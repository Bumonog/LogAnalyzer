import os

from log_parser import parse_file
from log_analyzer import calculate_statistics

from report_generator import (
    generate_txt_report,
    generate_json_report,
    generate_csv_report,
)


def print_header():
    """Выводит заголовок программы."""

    print("\n" + "=" * 50)
    print("             LOG ANALYZER")
    print("          Log File Analysis Tool")
    print("=" * 50)


def print_statistics(statistics):
    """Выводит результаты анализа лог-файла."""

    print("\n" + "-" * 50)
    print("               ANALYSIS RESULTS")
    print("-" * 50)

    # Выводим общее количество записей, включая некорректные строки.
    print(f"Total records:       {statistics['total_records']}")

    # Выводим количество корректно обработанных записей.
    print(f"Valid records:       {statistics['valid_records']}")

    # Выводим количество некорректных записей.
    print(f"Invalid records:     {statistics['invalid_records']}")

    # Выводим количество записей с уровнями ERROR и CRITICAL.
    print(f"Error count:         {statistics['error_count']}")

    # Выводим процент ошибок среди корректных записей.
    print(f"Error percentage:    {statistics['error_percentage']}%")

    print("\nStatistics by level:")

    # Выводим количество записей для каждого уровня логирования.
    for level, count in statistics["level_statistics"].items():
        print(f"  {level:<10} {count}")

    print("\nStatistics by module:")

    # Выводим количество записей для каждого модуля приложения.
    for module, count in statistics["module_statistics"].items():
        print(f"  {module:<10} {count}")

    print("\nTime range:")

    # Выводим время самого раннего события.
    print(f"  First event: {statistics['first_event']}")

    # Выводим время самого позднего события.
    print(f"  Last event:  {statistics['last_event']}")

    print("-" * 50)


def choose_reports():
    """
    Показывает меню выбора форматов отчётов.

    Возвращает список форматов, которые нужно сохранить.
    Пустой список означает отказ от сохранения отчётов.
    """

    while True:
        print("\n" + "=" * 50)
        print("              REPORT OPTIONS")
        print("=" * 50)

        print("1. TXT report")
        print("2. JSON report")
        print("3. CSV report")
        print("4. All reports")
        print("0. Do not save reports")
        print("=" * 50)

        choice = input("Your choice: ").strip()

        # Возвращаем список с форматом TXT.
        if choice == "1":
            return ["txt"]

        # Возвращаем список с форматом JSON.
        elif choice == "2":
            return ["json"]

        # Возвращаем список с форматом CSV.
        elif choice == "3":
            return ["csv"]

        # Возвращаем список всех доступных форматов.
        elif choice == "4":
            return ["txt", "json", "csv"]

        # Возвращаем пустой список, если отчёты не нужны.
        elif choice == "0":
            return []

        # Просим пользователя повторить ввод при ошибке.
        else:
            print("\nInvalid choice. Please try again.")


def save_reports(statistics, selected_reports, report_name="report"):
    """Сохраняет выбранные отчёты, не перезаписывая существующие."""

    if not selected_reports:
        print("\nReports were not saved.")
        return

    reports_dir = "reports"

    try:
        # Создаём папку reports, если её ещё нет.
        os.makedirs(reports_dir, exist_ok=True)

    except OSError as error:
        print(f"\nError creating reports directory: {error}")
        return

    # Определяем расширения выбранных форматов.
    extensions = {"txt": ".txt", "json": ".json", "csv": ".csv"}

    # Функции для создания отчётов.
    report_generators = {
        "txt": generate_txt_report,
        "json": generate_json_report,
        "csv": generate_csv_report,
    }

    # Сохраняем каждый формат отдельно.
    for report_type in selected_reports:
        extension = extensions[report_type]

        try:
            # Получаем список файлов в папке reports.
            existing_files = os.listdir(reports_dir)

            # Определяем максимальный номер для текущего формата.
            max_number = -1

            for file_name in existing_files:
                # Проверяем файл с исходным именем.
                if file_name == report_name + extension:
                    max_number = max(max_number, 0)

                # Проверяем файлы с числовым суффиксом.
                elif file_name.startswith(report_name + "(") and file_name.endswith(
                    extension
                ):
                    number_part = file_name[len(report_name) + 1 : -len(extension) - 1]

                    if number_part.isdigit():
                        max_number = max(max_number, int(number_part))

            # Если отчётов этого формата ещё нет,
            # используем исходное имя без номера.
            if max_number == -1:
                current_name = report_name
            else:
                current_name = f"{report_name}({max_number + 1})"

            file_path = os.path.join(reports_dir, current_name + extension)

            # Создаём отчёт.
            report_generators[report_type](statistics, file_path)

            print(f"Report saved: {file_path}")

        except OSError as error:
            print(f"Error saving {report_type} report: {error}")


def get_log_file_path():
    """
    Запрашивает у пользователя путь к лог-файлу
    и проверяет возможность его использования.

    Возвращает путь к файлу или None,
    если пользователь решил вернуться в главное меню.
    """

    while True:
        print("\n" + "=" * 50)
        print("              LOG FILE SELECTION")
        print("=" * 50)
        print("Enter the path to the log file.")
        print("Enter 0 to return to the main menu.")

        # Получаем путь, введённый пользователем.
        file_path = input("\nFile path: ").strip()

        # Проверяем, не ввёл ли пользователь пустую строку.
        if not file_path:
            print("Error: file path cannot be empty.")
            continue

        # Позволяем вернуться в главное меню.
        if file_path == "0":
            return None

        # Убираем внешние кавычки, если пользователь их добавил.
        # Это позволяет вводить пути с пробелами в кавычках.
        if (
            len(file_path) >= 2
            and file_path[0] == file_path[-1]
            and file_path[0] in ("'", '"')
        ):
            file_path = file_path[1:-1].strip()

        # Обрабатываем сокращённые пути, например ~/logs/sample.log.
        file_path = os.path.expanduser(file_path)

        # Проверяем, существует ли указанный путь.
        if not os.path.exists(file_path):
            print("\nError: the specified path does not exist.")
            continue

        # Проверяем, не указал ли пользователь папку вместо файла.
        if os.path.isdir(file_path):
            print("\nError: the specified path is a directory, not a file.")
            continue

        # Проверяем, что путь указывает на обычный файл.
        if not os.path.isfile(file_path):
            print("\nError: the specified path is not a regular file.")
            continue

        # Возвращаем корректный путь.
        return file_path


def get_report_name():
    """Запрашивает имя отчёта с именем report по умолчанию."""

    while True:
        report_name = input("\nEnter report name (default: report): ").strip()

        # Если пользователь ничего не ввёл,
        # используем имя report.
        if not report_name:
            return "report"

        # Убираем расширение, если пользователь его указал.
        report_name = os.path.splitext(report_name)[0]

        # Запрещаем символы, которые нельзя использовать
        # в имени файла, а также ввод пути к другой папке.
        invalid_characters = '<>:"/\\|?*'

        if report_name in (".", "..") or any(
            char in invalid_characters for char in report_name
        ):
            print("Invalid file name. Try again.")
            continue

        return report_name


def analyze_log_file():
    """Выполняет анализ выбранного пользователем лог-файла."""

    # Получаем путь к файлу и проверяем его.
    log_file = get_log_file_path()

    # Если пользователь вернулся в главное меню,
    # прекращаем выполнение текущей функции.
    if log_file is None:
        return

    print(f"\nSelected file: {os.path.abspath(log_file)}")
    print("\nReading log file...")

    try:
        # Читаем лог-файл и разделяем строки
        # на корректные записи и некорректные строки.
        entries, invalid_lines = parse_file(log_file)

    except PermissionError:
        # Обрабатываем ситуацию, когда нет прав на чтение файла.
        print("\nError: permission denied. Cannot read this file.")
        return

    except UnicodeDecodeError:
        # Обрабатываем ситуацию, когда файл имеет неподходящую кодировку.
        print("\nError: the file does not use UTF-8 encoding.")
        return

    except OSError as error:
        # Обрабатываем другие ошибки чтения файла.
        print(f"\nError while reading the file: {error}")
        return

    # Проверяем, содержит ли файл какие-либо строки.
    if not entries and not invalid_lines:
        print("\nWarning: the selected file is empty.")

    else:
        print("Log file successfully processed.")

    print("\nAnalyzing log data...")

    # Рассчитываем статистику по корректным и некорректным строкам.
    statistics = calculate_statistics(entries, invalid_lines)

    print("Analysis completed.")

    # Выводим результаты анализа в консоль.
    print_statistics(statistics)

    # Предлагаем пользователю выбрать форматы отчётов.
    selected_reports = choose_reports()

    if selected_reports:
        report_name = get_report_name()
        save_reports(statistics, selected_reports, report_name)
    else:
        save_reports(statistics, selected_reports)


def print_about():
    """Выводит информацию о программе."""

    print("\n" + "=" * 50)
    print("              ABOUT LOG ANALYZER")
    print("=" * 50)

    print("Log Analyzer is a console application for log analysis.")
    print("The program can:")
    print("- Read and parse log files.")
    print("- Detect invalid log records.")
    print("- Calculate statistics by log levels.")
    print("- Calculate statistics by application modules.")
    print("- Calculate the percentage of errors.")
    print("- Generate TXT, JSON and CSV reports.")

    print("=" * 50)


def main():
    """Главная функция программы. Управляет главным меню."""

    # Выводим заголовок при запуске программы.
    print_header()

    # Организуем постоянную работу главного меню.
    while True:
        print("\n" + "=" * 50)
        print("                 MAIN MENU")
        print("=" * 50)

        print("1. Analyze log file")
        print("2. About program")
        print("0. Exit")
        print("=" * 50)

        # Получаем выбор пользователя.
        choice = input("Your choice: ").strip()

        # Запускаем анализ лог-файла.
        if choice == "1":
            analyze_log_file()

        # Показываем информацию о программе.
        elif choice == "2":
            print_about()

        # Завершаем работу программы.
        elif choice == "0":
            print("\nThank you for using Log Analyzer!")
            print("Program finished.")
            break

        # Обрабатываем неправильный выбор.
        else:
            print("\nInvalid choice. Please try again.")


# Запускаем программу, если файл был запущен напрямую.
if __name__ == "__main__":
    try:
        main()

    except (KeyboardInterrupt, EOFError):
        # Позволяем корректно завершить программу через Ctrl+C
        # или при завершении ввода.
        print("\n\nProgram interrupted. Goodbye!")
