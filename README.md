# UDARTSEV Reels Engine · 0.1.1

Create short vertical videos from scripted chat conversations. The renderer runs locally on a CPU, uses Python, Pillow and FFmpeg, and needs no API keys or subscription.

![Three frames from the fictional auto-service demo](docs/preview.jpg)

**[Watch / download the sample MP4](https://github.com/Dima0813/udartsev-reels-engine/raw/main/docs/demo.mp4)** · **[Download the source ZIP](https://github.com/Dima0813/udartsev-reels-engine/archive/refs/heads/main.zip)** · **[Report a bug or share your first render](https://github.com/Dima0813/udartsev-reels-engine/issues/new/choose)**

## First video in three steps / Первый ролик за три шага

1. Install [Python 3.12 x64](https://www.python.org/downloads/windows/) if needed.
2. Download the source ZIP using the link above and extract all files to a writable folder.
3. Double-click `CHECK_WINDOWS.cmd`. Wait for PASS and the demo MP4 to open. Edit `demo.json` in a text editor, then double-click `START.cmd` to make your own video.

**По-русски:** установите Python 3.12, скачайте ZIP и распакуйте. Запустите CHECK_WINDOWS.cmd двойным щелчком. После PASS измените demo.json (Блокнот, UTF-8) и запустите START.cmd.

If the dependency download fails with a connection or SSL error, see [offline setup](docs/windows-offline.md). Do not disable certificate checks.

We are looking for first-time testers. A short report of what worked or failed is valuable, even without a finished video. There is no requirement to star or fork the project.

## Verified demo

On Windows 11 x64 using Python 3.12.10, the maintainer's laptop completed all three unit tests and the render-and-decode smoke test on 2026-12-31. The 14.8-second demo produced 444 frames at 1080 × 1920, 30 fps, with audio cues verified. The smoke test took 20.5 seconds, excluding installation. A Linux x64 smoke test also passed (35.5 seconds). These are individual runs, not performance guarantees.

## Проверка Windows / Windows smoke test

Распакуйте в новую папку. Нужен Python 3.12 x64 с py или python в PATH и интернет при первом запуске. Запустите CHECK_WINDOWS.cmd двойным щелчком. Дождитесь PASS или FAIL. В папке появится CHECK.txt. При успехе откроется check-demo.mp4. Сверьте текст и звуки. При ошибке проверьте журнал перед отправкой: он может содержать локальные пути. Проверка перезаписывает только свои отчёт и тестовый ролик, не reel.mp4. Не редактируйте demo.json до первой проверки.

Run CHECK_WINDOWS.cmd from a clean extracted folder. It creates a local virtual environment, installs wheels, runs tests, renders the demo and checks frame count, dimensions, fps, picture change, audio length and cue presence. See CHECK.txt. The Windows workflow runs the same command with --ci to skip player and pause. On Linux run .venv/bin/python check_engine.py after setup.

Render a scripted chat and a summary card as a portrait MP4. A single JSON timeline drives animated messages and synthesized notification sounds. No browser, dedicated GPU, API keys or paid services required. No AI generation, voice-over or live messaging; the built-in layout includes Russian section labels. The demo is fictional.

## Windows / Быстрый запуск

Распакуйте архив в отдельную папку. Нужен Python 3.12 x64 с поддержкой py или python в PATH. Дважды нажмите START.cmd. При первом запуске нужен интернет для загрузки двух пакетов. Файл reel.mp4 откроется после сборки. Повторный запуск заменит его. Сохраните нужный результат под другим именем. Для смены текста откройте demo.json в Блокноте и сохраните в UTF-8. Для запуска без проверки пакетов используйте команду ниже из папки проекта:

    .venv\Scripts\python.exe render.py demo.json reel.mp4

On Windows with Python 3.12 x64, extract the archive and run START.cmd. It sets up a local virtual environment and opens reel.mp4. The render and verification script have passed on Windows 11 x64 with local copies of the dependencies; START.cmd is a separate convenience launcher.

## Linux / macOS

Use Python 3.12, an installed Arial or DejaVu Sans font family and a supported imageio-ffmpeg wheel.

    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python render.py demo.json reel.mp4
    .venv/bin/python -m unittest

## Edit demo.json

- title, accent: two headline lines. channel: conversation label.
- messages: chronological array. at = seconds, me = true for a business reply (right), false for a customer (left), t = message. Space starts by ≥0.5 s. Max six wrapped lines per bubble. Old messages scroll away.
- finish: start of the final card, at least one second after the last message. summary, result: headline lines. details: 1–3 short strings. cta: closing line.
- duration: total seconds, at least two after finish, up to 90. Output: 1080×1920, 30 fps, H.264 + AAC. Existing target is replaced only after successful encoding.
- Use short printable labels, no emoji or line breaks. Fonts vary by OS. Check text fit and read the full preview before posting.

## Feedback and development

[Open an issue](https://github.com/Dima0813/udartsev-reels-engine/issues/new/choose) using the bug report or first-render template. Report the OS, Python version, anonymized JSON and expected vs. actual result. Add a regression test when changing layout or timing. Do not include real customer conversations or credentials.

MIT for the project source. Pillow and imageio-ffmpeg (including its supplied FFmpeg) are installed separately under their own licenses. System fonts and binaries are not bundled.
