#!/usr/bin/env python3
"""
Конвертер изображений в PNG формат.
Поддерживает различные форматы: JPEG, WebP, GIF, BMP, TIFF, SVG, и другие.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from PIL import Image
import cairosvg

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Поддерживаемые форматы расширений
SUPPORTED_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff', '.tif',
    '.ico', '.svg', '.ppm', '.pgm', '.pbm'
}

class PNGConverter:
    """Класс для конвертации изображений в PNG формат."""
    
    def __init__(self, quality=90, background='white'):
        """
        Инициализация конвертера.
        
        Args:
            quality (int): Качество PNG (0-100)
            background (str): Цвет фона для изображений без альфа-канала
        """
        self.quality = quality
        self.background = background
    
    def convert_file(self, input_path, output_path, width=None, height=None):
        """
        Конвертирует один файл в PNG.
        
        Args:
            input_path (str): Путь к входному файлу
            output_path (str): Путь к выходному файлу
            width (int, optional): Ширина выходного изображения
            height (int, optional): Высота выходного изображения
        
        Returns:
            bool: True если конвертация успешна, False иначе
        """
        try:
            input_path = Path(input_path)
            output_path = Path(output_path)
            
            # Проверка существования входного файла
            if not input_path.exists():
                logger.error(f"Файл не найден: {input_path}")
                return False
            
            # Проверка расширения
            if input_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                logger.error(f"Неподдерживаемый формат: {input_path.suffix}")
                return False
            
            # Создание директории для выходного файла если нужно
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Обработка SVG отдельно
            if input_path.suffix.lower() == '.svg':
                return self._convert_svg(input_path, output_path, width, height)
            
            # Обработка других форматов изображений
            return self._convert_image(input_path, output_path, width, height)
            
        except Exception as e:
            logger.error(f"Ошибка при конвертации {input_path}: {e}")
            return False
    
    def _convert_svg(self, input_path, output_path, width=None, height=None):
        """
        Конвертирует SVG файл в PNG.
        
        Args:
            input_path (Path): Путь к SVG файлу
            output_path (Path): Путь к выходному PNG файлу
            width (int, optional): Ширина
            height (int, optional): Высота
        
        Returns:
            bool: True если успешно
        """
        try:
            # Чтение SVG
            with open(input_path, 'r', encoding='utf-8') as f:
                svg_content = f.read()
            
            # Конвертация SVG в PNG
            png_data = cairosvg.svg2png(
                bytestring=svg_content.encode('utf-8'),
                write_to=None,
                output_width=width,
                output_height=height,
                background_color=self.background
            )
            
            # Сохранение PNG
            with open(output_path, 'wb') as f:
                f.write(png_data)
            
            logger.info(f"Конвертирован: {input_path} -> {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при конвертации SVG {input_path}: {e}")
            return False
    
    def _convert_image(self, input_path, output_path, width=None, height=None):
        """
        Конвертирует растровое изображение в PNG.
        
        Args:
            input_path (Path): Путь к входному файлу
            output_path (Path): Путь к выходному PNG файлу
            width (int, optional): Ширина
            height (int, optional): Высота
        
        Returns:
            bool: True если успешно
        """
        try:
            # Открытие изображения
            with Image.open(input_path) as img:
                # Конвертация в RGB/RGBA если нужно
                if img.mode in ('P', '1', 'L', 'CMYK'):
                    if 'transparency' in img.info:
                        img = img.convert('RGBA')
                    else:
                        img = img.convert('RGB')
                elif img.mode == 'LA':
                    img = img.convert('RGBA')
                
                # Изменение размера если указано
                if width or height:
                    if not width:
                        width = int(img.width * height / img.height)
                    elif not height:
                        height = int(img.height * width / img.width)
                    
                    # Используем LANCZOS для качественного ресайза
                    img = img.resize((width, height), Image.Resampling.LANCZOS)
                
                # Сохранение в PNG
                save_kwargs = {'optimize': True}
                if self.quality is not None:
                    save_kwargs['compress_level'] = min(9, 9 - self.quality // 10)
                
                img.save(output_path, 'PNG', **save_kwargs)
            
            logger.info(f"Конвертирован: {input_path} -> {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при конвертации {input_path}: {e}")
            return False
    
    def convert_directory(self, input_dir, output_dir, width=None, height=None):
        """
        Конвертирует все изображения в директории рекурсивно.
        
        Args:
            input_dir (str): Входная директория
            output_dir (str): Выходная директория
            width (int, optional): Ширина
            height (int, optional): Высота
        
        Returns:
            tuple: (успешные, неуспешные) количество файлов
        """
        input_dir = Path(input_dir)
        output_dir = Path(output_dir)
        
        if not input_dir.exists():
            logger.error(f"Директория не найдена: {input_dir}")
            return 0, 0
        
        success_count = 0
        fail_count = 0
        
        # Рекурсивный поиск файлов
        for file_path in input_dir.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                # Определяем выходной путь
                relative_path = file_path.relative_to(input_dir)
                output_path = output_dir / relative_path.with_suffix('.png')
                
                # Конвертируем файл
                if self.convert_file(file_path, output_path, width, height):
                    success_count += 1
                else:
                    fail_count += 1
        
        logger.info(f"Конвертация завершена. Успешно: {success_count}, Ошибок: {fail_count}")
        return success_count, fail_count


def parse_arguments():
    """Парсинг аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description='Конвертер изображений в PNG формат',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s --input image.jpg --output image.png
  %(prog)s --input-dir ./photos --output-dir ./png_photos
  %(prog)s --input logo.svg --output logo.png --width 512 --height 512
  %(prog)s --input photo.jpg --output photo.png --quality 95
        """
    )
    
    # Группа ввода
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--input', '-i', help='Входной файл')
    input_group.add_argument('--input-dir', help='Входная директория')
    
    # Группа вывода
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument('--output', '-o', help='Выходной файл')
    output_group.add_argument('--output-dir', help='Выходная директория')
    
    # Опции обработки
    parser.add_argument('--width', '-w', type=int, help='Ширина выходного изображения')
    parser.add_argument('--height', '-H', type=int, help='Высота выходного изображения')
    parser.add_argument('--quality', '-q', type=int, default=90,
                       help='Качество PNG (0-100, по умолчанию 90)')
    parser.add_argument('--background', '-b', default='white',
                       help='Цвет фона для прозрачных изображений (по умолчанию white)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Подробный вывод')
    parser.add_argument('--version', action='version',
                       version='PNG Converter 1.0.0')
    
    return parser.parse_args()


def main():
    """Основная функция."""
    args = parse_arguments()
    
    # Настройка логирования
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Проверка качества
    if args.quality < 0 or args.quality > 100:
        logger.error("Качество должно быть в диапазоне 0-100")
        sys.exit(1)
    
    # Создание конвертера
    converter = PNGConverter(quality=args.quality, background=args.background)
    
    # Обработка директории
    if args.input_dir:
        if not args.output_dir:
            logger.error("Для директории необходимо указать --output-dir")
            sys.exit(1)
        
        success, fail = converter.convert_directory(
            args.input_dir,
            args.output_dir,
            args.width,
            args.height
        )
        
        if fail > 0:
            sys.exit(1)
    
    # Обработка одного файла
    else:
        if not args.output:
            # Автоматически генерируем имя выходного файла
            input_path = Path(args.input)
            output_path = input_path.with_suffix('.png')
            args.output = str(output_path)
        
        success = converter.convert_file(
            args.input,
            args.output,
            args.width,
            args.height
        )
        
        if not success:
            sys.exit(1)
    
    logger.info("Конвертация завершена успешно!")


if __name__ == '__main__':
    main()