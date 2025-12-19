# PNG Converter

Командная утилита для преобразования изображений различных форматов в PNG.

## Поддерживаемые форматы

- **Растровые изображения:** JPEG/JPG, WebP, GIF, BMP, TIFF, ICO, PPM, PGM, PBM
- **Векторные изображения:** SVG (конвертируются в растровое изображение с указанным размером)
- **Другие форматы:** PNG (уже PNG, но можно пережать или изменить размер)

## Установка

### Требования
- Python 3.8+
- Pillow
- CairoSVG (для конвертации SVG)

### Установка через pip
```bash
pip install pillow cairosvg
```

Или клонируйте репозиторий и установите зависимости:
```bash
git clone https://github.com/yourusername/png-converter.git
cd png-converter
pip install -r requirements.txt
```

## Использование

### Базовое использование
```bash
python png_converter.py --input input.jpg --output output.png
```

### Пакетная конвертация
```bash
python png_converter.py --input-dir ./images --output-dir ./converted
```

### Конвертация SVG с указанием размера
```bash
python png_converter.py --input logo.svg --output logo.png --width 512 --height 512
```

### Качество PNG (сжатие)
```bash
python png_converter.py --input photo.jpg --output photo.png --quality 95
```

### Опции командной строки
```
--input, -i          Входной файл или директория
--output, -o         Выходной файл или директория
--input-dir          Директория с входными файлами
--output-dir         Директория для выходных файлов
--width, -w          Ширина выходного изображения (опционально)
--height, -h         Высота выходного изображения (опционально)
--quality, -q        Качество PNG (0-100, по умолчанию 90)
--background, -b     Цвет фона для прозрачных изображений (например, "white", "#FFFFFF")
--help               Показать справку
--version            Показать версию
```

## Примеры

```bash
# Конвертация одного файла
python png_converter.py --input image.webp --output image.png

# Конвертация всех изображений в директории
python png_converter.py --input-dir ./photos --output-dir ./png_photos

# Изменение размера при конвертации
python png_converter.py --input large.jpg --output small.png --width 800 --height 600

# Конвертация SVG с белым фоном
python png_converter.py --input diagram.svg --output diagram.png --width 1024 --background white

# Конвертация с максимальным качеством
python png_converter.py --input photo.jpeg --output photo.png --quality 100
```

## Особенности

- **Сохранение прозрачности:** PNG с альфа-каналом сохраняется корректно
- **Автоматическое определение формата:** По расширению файла
- **Пакетная обработка:** Рекурсивная обработка всех изображений в директории
- **Обработка ошибок:** Информативные сообщения при проблемах
- **Логирование:** Опциональное логирование процесса конвертации

## Лицензия

MIT