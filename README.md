# Passport Photo Bot

Telegram-бот для создания фото на документы из обычного фото. Обработка за 60 секунд — без поездок в фотоателье.

## Features

- **2 Telegram бота**: RU (русский) + GLOBAL (английский)
- **Обработка фото**: детекция лица, удаление фона, выравнивание, цветокоррекция
- **Форматы**: США (2x2 inch), ЕС (35x45mm), Россия (35x45mm) + другие документы
- **PDF для печати**: лист 10x15 см с 4-6 фото
- **Оплата**: Telegram Stars (100 для RU, 150-200 для GLOBAL)
- **1 бесплатное превью** — попробуйте перед покупкой
- **Переделка бесплатно** после оплаты
- **Вирусная механика**: кнопка "Поделиться с другом"
- **Аналитика**: загрузки, конверсия, ошибки
- **Автоудаление**: фото хранятся <= 24 часов

## Quick Start

### 1. Environment Setup

```bash
cp .env.example .env
# Edit .env with your tokens:
# RU_BOT_TOKEN=your_ru_bot_token_from_BotFather
# GLOBAL_BOT_TOKEN=your_global_bot_token_from_BotFather
```

### 2. Docker (Recommended)

```bash
docker-compose up -d
```

API will be available at `http://localhost:8000`
- Health check: `GET /health`
- Stats: `GET /stats`
- API docs: `GET /docs`

### 3. Run Bots (Polling Mode)

```bash
# Run both bots
python run_bots.py

# Or run individually
python -m bots.bot_ru
python -m bots.bot_global
```

### 4. Install Dependencies (without Docker)

```bash
pip install -r requirements.txt
```

> Note: `face-recognition` requires CMake and Boost. The code includes fallbacks if these libraries are unavailable.

## Project Structure

```
passport-photo-bot/
|__ requirements.txt           # Python dependencies
|__ Dockerfile                 # Docker image
|__ docker-compose.yml         # Docker Compose setup
|__ run_bots.py               # Run both bots (dev)
|__ .env.example              # Environment template
|
|__ config/                   # Configuration
|   |__ settings.py           # Pydantic settings (.env)
|   |__ formats.py            # Photo format registry
|
|__ core/                     # Core services
|   |__ models.py             # Pydantic models
|   |__ storage.py            # File storage
|   |__ analytics.py          # Analytics tracking
|   |__ limits.py             # Free preview limits
|
|__ engine/                   # Image processing
|   |__ face_detector.py      # Face detection + fallback
|   |__ background_remover.py # Background removal + fallback
|   |__ photo_processor.py    # Main processing pipeline
|   |__ pdf_generator.py      # PDF print sheet generator
|
|__ payment/                  # Payments
|   |__ stars.py              # Telegram Stars integration
|
|__ bots/                     # Telegram bots
|   |__ i18n.py               # Translations (RU/EN)
|   |__ keyboards.py          # Keyboard layouts
|   |__ handlers.py           # Message handlers
|   |__ bot_ru.py             # RU bot entry point
|   |__ bot_global.py         # GLOBAL bot entry point
|
|__ api/                      # FastAPI backend
|   |__ main.py               # API endpoints
|
|__ tests/                    # Tests (placeholder)
```

## UX Flow

```
[Start] --> [Instruction] --> [Select Country]
                                   |
                          [Select Document]
                                   |
                             [Confirm]
                                   |
                        [Upload Photo]
                                   |
                         [Processing ~60s]
                                   |
                         [Preview with watermark]
                                   |
                    [Pay with Stars] --> [Download Photo + PDF]
                                   |
                              [Retake (free)]
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/stats` | Analytics statistics |
| GET | `/stats?period_hours=24` | Stats for last 24h |
| POST | `/cleanup` | Manually clean old files |
| GET | `/docs` | Swagger UI documentation |

## Photo Processing Pipeline

1. **Face Detection** — `face_recognition` library with fallback to center heuristic
2. **Quality Validation** — face size, brightness, sharpness checks
3. **Head Alignment** — rotate based on eye positions
4. **Background Removal** — `rembg` with brightness-threshold fallback
5. **Scaling** — head occupies 50-80% of frame (per format)
6. **Centering** — eyes at specified position from bottom
7. **Crop** — exact pixel dimensions for format
8. **Light Correction** — auto-contrast + brightness
9. **Watermark** — diagonal "PREVIEW" text (if not paid)
10. **Print Sheet** — 10x15cm layout with 4-6 copies

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `RU_BOT_TOKEN` | — | Telegram token for RU bot |
| `GLOBAL_BOT_TOKEN` | — | Telegram token for GLOBAL bot |
| `API_HOST` | 0.0.0.0 | API bind address |
| `API_PORT` | 8000 | API port |
| `STARS_PRICE_RU` | 100 | Price in Stars (RU bot) |
| `STARS_PRICE_GLOBAL` | 150 | Price in Stars (GLOBAL bot) |
| `FREE_PREVIEWS` | 1 | Free previews per user |
| `STORAGE_DIR` | ./data | Data directory |
| `MAX_FILE_AGE_HOURS` | 24 | Auto-delete after N hours |

## Tech Stack

- **Python 3.11**
- **FastAPI** — REST API
- **python-telegram-bot 20+** — Telegram bots (async)
- **Pillow** — Image processing
- **face-recognition** — Face detection (with fallback)
- **rembg** — Background removal (with fallback)
- **ReportLab** — PDF generation
- **Pydantic v2** — Data validation & settings
- **Docker** + **Docker Compose**

## Monetization

- **Free**: 1 preview with watermark (no download)
- **Paid**: Remove watermark + download photo + PDF print sheet
- **Price**: 100 Stars (RU) / 150-200 Stars (GLOBAL)
- **Retakes**: Free after payment

## Privacy & Security

- All photos auto-deleted after 24 hours
- No data shared with third parties
- File-based storage (swappable for S3)
- Unique job IDs (UUID v4)

## License

MIT
