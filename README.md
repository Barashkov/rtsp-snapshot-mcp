# rtsp-snapshot-mcp

MCP-сервер для получения снимков с RTSP-камер. Использует ffmpeg для захвата кадра и возвращает JPEG изображение LLM для анализа.

## Зависимости

- Python 3.10+
- ffmpeg (доступен в PATH)
- [fastmcp](https://github.com/jlowin/fastmcp) >= 2.0.0

## Установка

```bash
pip install "fastmcp>=2.0.0"
```

## Запуск

```bash
python rtsp-snapshot-mcp.py
```

Сервер работает через stdio-транспорт и ожидает MCP-запросы.

## Docker

```bash
docker build -t rtsp-snapshot-mcp .
docker run -i --rm -e RTSP_URL=rtsp://user:pass@192.168.1.100/stream rtsp-snapshot-mcp
```

## Конфигурация

| Переменная | По умолчанию | Описание |
|---|---|---|
| `RTSP_URL` | — | URL камеры по умолчанию (если не передан в вызове) |
| `FFMPEG_BIN` | `ffmpeg` | Путь к бинарнику ffmpeg |
| `RTSP_TRANSPORT` | `tcp` | Протокол транспорта RTSP |
| `FFMPEG_TIMEOUT` | `20` | Таймаут ffmpeg в секундах |
| `MAX_IMAGE_DIMENSION` | `512` | Максимальная ширина кадра в пикселях (64–2560) |

## MCP-инструмент

### `rtsp_snapshot`

Делает снимок с RTSP-камеры и возвращает JPEG.

**Параметры:**

| Параметр | Тип | Описание |
|---|---|---|
| `rtsp_url` | string (опционально) | URL камеры. Если не указан — берётся из `RTSP_URL` |
| `max_width` | integer (опционально) | Максимальная ширина в px (64–2560). По умолчанию из `MAX_IMAGE_DIMENSION` |

**Пример вызова:**

```json
{
  "rtsp_url": "rtsp://admin:pass@192.168.1.10:554/stream1",
  "max_width": 1024
}
```

**Ответ:** массив из JSON-метаданных и JPEG-изображения.

## Использование с OpenCode

Добавьте в `opencode.json`:

```json
{
  "mcpServers": {
    "rtsp": {
      "type": "stdio",
      "command": "python",
      "args": ["/path/to/rtsp-snapshot-mcp.py"],
      "env": {
        "RTSP_URL": "rtsp://user:pass@192.168.1.100/stream"
      }
    }
  }
}
```

## Использование с LibreChat

Добавьте в `librechat.yml`:

```yaml
mcpServers:
  rtsp-snapshot:
    type: stdio
    command: docker
    args:
      - run
      - --rm
      - -i
      - --network
      - host
      - -e
      - RTSP_URL=rtsp://admin:pass@192.168.1.100:554/Streaming/Channels/101
      - -e
      - RTSP_TRANSPORT=tcp
      - -e
      - FFMPEG_TIMEOUT=20
      - -e
      - MAX_IMAGE_DIMENSION=512
      - rtsp-snapshot-mcp
    timeout: 60000
    initTimeout: 30000
```

## Лицензия

MIT
