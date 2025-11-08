# main.py
"""
Точка входа в систему диаризации и распознавания речи
Контекстные теги: #entrypoint #cli #diarization
"""

<begin-imports-main>
import sys
import os
from pathlib import Path
import argparse
from tqdm import tqdm

# Локальные импорты
from config.base_config import get_config
from core.logging import create_logger
from pipelines.full_diarization import FullDiarizationPipeline
<end-imports-main>

<begin-logger-setup>
# Настройка логгера для основного модуля
logger = create_logger("main")
<end-logger-setup>

def parse_arguments():
    """Парсинг аргументов командной строки"""
    <begin-argparse-setup>
    parser = argparse.ArgumentParser(description='Система диаризации и распознавания речи')
    
    parser.add_argument('input', type=str, help='Путь к аудио/видео файлу или директории')
    parser.add_argument('--output', type=str, default=None, help='Директория для сохранения результатов')
    parser.add_argument('--model-dir', type=str, default=None, help='Директория для моделей')
    parser.add_argument('--device', type=str, choices=['cuda', 'cpu'], default=None, help='Устройство для вычислений')
    parser.add_argument('--debug', action='store_true', help='Режим отладки')
    
    return parser.parse_args()
    <end-argparse-setup>

def process_single_file(pipeline, file_path: Path, output_dir: Path):
    """Обработка одного файла"""
    <begin-single-file-processing>
    logger.info(f"Обработка файла: {file_path.name}", context={
        'file_path': str(file_path),
        'file_size': file_path.stat().st_size
    })
    
    try:
        result = pipeline.run(str(file_path))
        
        # Сохранение результатов
        output_file = output_dir / f"{file_path.stem}_transcript.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("РЕЗУЛЬТАТ ДИАРИЗАЦИИ И РАСПОЗНАВАНИЯ РЕЧИ\n")
            f.write("=" * 60 + "\n\n")
            
            for seg in result['segments']:
                f.write(f"[{seg['start']:.1f}s - {seg['end']:.1f}s] {seg['speaker']}: {seg['text']}\n")
        
        logger.info(f"Результат сохранен: {output_file.name}", context={
            'output_file': str(output_file),
            'segments_count': len(result['segments'])
        })
        
        return True
    except Exception as e:
        logger.error(f"Ошибка при обработке файла {file_path.name}: {str(e)}", context={
            'file_path': str(file_path),
            'error_type': type(e).__name__
        })
        return False
    <end-single-file-processing>

def main():
    """Основная функция"""
    <begin-main-function>
    # Парсинг аргументов
    args = parse_arguments()
    
    # Настройка режима отладки
    if args.debug:
        global DEBUG_MODE
        DEBUG_MODE = True
        logger.info("Включен режим отладки")
    
    # Загрузка конфигурации
    config = get_config()
    
    # Валидация конфигурации
    if not config.validate_config():
        logger.critical("Ошибка валидации конфигурации. Завершение работы.")
        sys.exit(1)
    
    # Настройка путей вывода
    output_dir = Path(args.output) if args.output else Path(config.OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Инициализация пайплайна
    logger.info("Инициализация пайплайна диаризации...", context={
        'device': args.device or config.ASR_DEVICE,
        'model': config.ASR_MODEL
    })
    
    pipeline = FullDiarizationPipeline(
        model_dir=args.model_dir or str(config.MODEL_DIR),
        device=args.device or config.ASR_DEVICE,
        config=config
    )
    
    # Обработка файлов
    input_path = Path(args.input)
    
    if input_path.is_file():
        process_single_file(pipeline, input_path, output_dir)
    elif input_path.is_dir():
        logger.info(f"Пакетная обработка директории: {input_path.name}")
        supported_files = [
            f for f in input_path.iterdir() 
            if f.is_file() and f.suffix.lower() in config.SUPPORTED_FORMATS
        ]
        
        logger.info(f"Найдено файлов для обработки: {len(supported_files)}")
        
        success_count = 0
        for file_path in tqdm(supported_files, desc="Обработка файлов"):
            if process_single_file(pipeline, file_path, output_dir):
                success_count += 1
        
        logger.info(f"Обработка завершена: {success_count}/{len(supported_files)} файлов успешно обработано")
    else:
        logger.error(f"Неверный путь: {args.input}")
        sys.exit(1)
    <end-main-function>

if __name__ == "__main__":
    <begin-main-guard>
    try:
        main()
        logger.info("Работа системы завершена успешно")
    except KeyboardInterrupt:
        logger.warning("Работа прервана пользователем")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Критическая ошибка: {str(e)}", context={
            'error_type': type(e).__name__,
            'stack_trace': str(e.__traceback__)
        })
        sys.exit(1)
    <end-main-guard>

