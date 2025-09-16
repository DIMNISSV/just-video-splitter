# video_splitter/__main__.py

import argparse
# Используем относительный импорт, чтобы Python нашел core.py внутри пакета
from .core import check_ffmpeg_tools, split_video, merge_videos


def main():
    check_ffmpeg_tools()

    parser = argparse.ArgumentParser(
        prog="video_splitter",
        description="Утилита для разделения и объединения видео без перекодирования."
    )
    subparsers = parser.add_subparsers(dest='command', required=True, help='Доступные команды')

    # --- Команда 'split' ---
    parser_split = subparsers.add_parser('split', help='Разделить видео на фрагменты.')
    parser_split.add_argument('input_file', type=str, help='Путь к входному видеофайлу.')
    parser_split.add_argument('output_dir', type=str, help='Папка для сохранения фрагментов.')
    group = parser_split.add_mutually_exclusive_group(required=True)
    group.add_argument('--duration', '-d', type=int, help='Длительность каждого фрагмента в секундах.')
    group.add_argument('--size', '-s', type=str, help='Примерный размер фрагмента (например, 10M, 500K).')

    # --- Команда 'merge' ---
    parser_merge = subparsers.add_parser('merge', help='Объединить фрагменты из папки.')
    parser_merge.add_argument('input_dir', type=str, help='Папка с видеофрагментами.')
    parser_merge.add_argument('output_file', type=str, help='Имя выходного объединенного файла.')

    args = parser.parse_args()

    if args.command == 'split':
        split_video(args.input_file, args.output_dir, segment_duration=args.duration, segment_size=args.size)
    elif args.command == 'merge':
        merge_videos(args.input_dir, args.output_file)


if __name__ == "__main__":
    main()
