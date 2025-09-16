# video_splitter/core.py

import os
import subprocess
import sys
import shlex


def run_ffmpeg_with_progress(command):
    """Запускает команду FFmpeg и выводит ее прогресс из stderr в реальном времени."""
    print(f"Выполнение команды: {' '.join(shlex.quote(c) for c in command)}", file=sys.stderr)
    process = subprocess.Popen(
        command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding='utf-8', errors='replace', bufsize=1
    )
    for line in process.stderr:
        print(line.strip(), file=sys.stderr, flush=True)
    process.wait()
    return process.returncode


def check_ffmpeg_tools():
    """Проверяет наличие ffmpeg и ffprobe."""
    for tool in ['ffmpeg', 'ffprobe']:
        try:
            subprocess.run([tool, '-version'], check=True, capture_output=True, text=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"Ошибка: {tool} не найден. Установите FFmpeg и добавьте его в системный PATH.", file=sys.stderr)
            sys.exit(1)


def get_video_duration(file_path):
    """Получает длительность видео в секундах."""
    command = [
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', file_path
    ]
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')
        return float(result.stdout.strip())
    except Exception as e:
        print(f"Предупреждение: не удалось получить длительность для '{file_path}'. Ошибка: {e}", file=sys.stderr)
        return 0.0


def split_video_by_size_loop(input_file, output_dir, segment_size, extension):
    """Разделяет видео по размеру, используя надежный циклический метод с проверкой на стагнацию."""
    print(f"Разделение по размеру: каждый фрагмент ~{segment_size}.")

    total_duration_processed = 0.0
    file_index = 0

    while True:
        output_path = os.path.join(output_dir, f"fragment_{file_index:03d}{extension}")
        command = [
            'ffmpeg', '-hide_banner', '-y',
            '-ss', str(total_duration_processed),
            '-i', input_file,
            '-fs', segment_size,
            '-c', 'copy', '-map', '0',
            output_path
        ]

        print(f"\n--- Создание фрагмента {file_index} ---")
        run_ffmpeg_with_progress(command)

        # 1. Главная проверка на выход: был ли вообще создан файл?
        if not os.path.exists(output_path) or os.path.getsize(output_path) < 1024:
            print("--- Завершение: достигнут конец исходного файла (фрагмент не создан). ---")
            if os.path.exists(output_path):
                os.remove(output_path)
            break

        # 2. Получаем длительность созданного куска
        created_segment_duration = get_video_duration(output_path)

        # Считаем этот фрагмент успешным
        file_index += 1

        # 3. ПРОВЕРКА НА СТАГНАЦИЮ: если фрагмент очень короткий, это последний кусок.
        # Это предотвращает бесконечный цикл на последних кадрах.
        if created_segment_duration < 1:
            if os.path.exists(output_path):
                os.remove(output_path)
            print(
                f"--- Финальный фрагмент (длительность: {created_segment_duration:.2f}s) создан. Завершение работы. ---")
            break

        print(
            f"--- Фрагмент {file_index - 1} успешно создан (длительность: {created_segment_duration:.2f}s). Готовлюсь к следующему. ---")
        total_duration_processed += created_segment_duration

    print(f"\nВидео успешно разделено на {file_index} фрагмент(ов) в папку: {output_dir}")


def split_video(input_file, output_dir, segment_duration=None, segment_size=None):
    """Главная функция разделения."""
    if not os.path.exists(input_file):
        print(f"Ошибка: Входной файл не найден: {input_file}", file=sys.stderr)
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Создана директория: {output_dir}")

    _, extension = os.path.splitext(input_file)

    if segment_size:
        split_video_by_size_loop(input_file, output_dir, segment_size, extension)

    elif segment_duration:
        # Этот блок остается без изменений, т.к. сегментатор ffmpeg работает иначе
        print(f"Разделение по времени: каждый фрагмент ~{segment_duration} секунд.")
        output_template = os.path.join(output_dir, f"fragment_%03d{extension}")
        command = [
            'ffmpeg', '-hide_banner', '-y', '-i', input_file, '-c', 'copy', '-map', '0',
            '-f', 'segment', '-segment_time', str(segment_duration),
            '-reset_timestamps', '1', output_template
        ]
        print("\n--- Запуск FFmpeg для разделения по времени ---")
        run_ffmpeg_with_progress(command)
        print("--- FFmpeg завершил работу ---")
        print(f"Видео успешно разделено на фрагменты в папку: {output_dir}")


def merge_videos(input_dir, output_file):
    """Соединяет видеофрагменты из папки."""
    if not os.path.isdir(input_dir):
        print(f"Ошибка: Директория с фрагментами не найдена: {input_dir}", file=sys.stderr)
        return

    try:
        fragments = sorted([f for f in os.listdir(input_dir) if f.startswith('fragment_')])
    except FileNotFoundError:
        print(f"Ошибка: не удалось прочитать директорию {input_dir}", file=sys.stderr)
        return

    if not fragments:
        print(f"В директории {input_dir} не найдено файлов-фрагментов для объединения.")
        return

    list_file_path = os.path.join(input_dir, "file_list.txt")
    with open(list_file_path, 'w', encoding='utf-8') as f:
        for fragment in fragments:
            f.write(f"file '{fragment}'\n")

    command = [
        'ffmpeg', '-hide_banner', '-y', '-f', 'concat', '-safe', '0', '-i', list_file_path,
        '-c', 'copy', output_file
    ]

    print("\n--- Запуск FFmpeg для объединения фрагментов ---")
    run_ffmpeg_with_progress(command)
    print("--- FFmpeg завершил работу ---")
    print(f"Видео успешно собрано в файл: {output_file}")

    os.remove(list_file_path)
