# UDARTSEV Reels Engine · 0.6.0

Create short vertical videos from scripted chat conversations. The renderer runs locally on a CPU, uses Python, Pillow and FFmpeg, and needs no API keys or subscription.

![Five different scenes in a single reel](docs/timeline.jpg)

**[Watch / download the classic sample MP4](https://github.com/Dima0813/udartsev-reels-engine/raw/main/docs/demo.mp4)** · **[Download the source ZIP](https://github.com/Dima0813/udartsev-reels-engine/archive/refs/heads/main.zip)** · **[Report a bug or share your first render](https://github.com/Dima0813/udartsev-reels-engine/issues/new/choose)**

## First video in three steps / Первый ролик за три шага

1. Install [Python 3.12 x64](https://www.python.org/downloads/windows/) if needed.
2. Download the source ZIP using the link above and extract all files to a writable folder.
3. Double-click `START_EDITOR.cmd`. The local editor opens in your browser. Edit the demo or choose scene layouts on the timeline, preview a frame, click **Render MP4**, then **Download MP4**. Keep the command window open until the download finishes.

**По-русски:** установите Python 3.12, скачайте ZIP и распакуйте в отдельную папку. Дважды нажмите `START_EDITOR.cmd`. В браузере откроется редактор. Измените заголовок, реплики и финал. Нажмите «Собрать MP4», затем «Скачать MP4». Не закрывайте окно запуска до сохранения файла.

If the dependency download fails with a connection or SSL error, see [offline setup](docs/windows-offline.md). Do not disable certificate checks.

We are looking for first-time testers. A short report of what worked or failed is valuable, even without a finished video. There is no requirement to star or fork the project.

## 0.6: brief, glass dashboard, local speech and captions

- **Video from a brief / Ролик по заданию:** enter the topic, problem, solution and CTA, then create an editable five-scene scenario. This is a deterministic Russian business template, not an LLM; review and adapt it before posting.
- **Glass dashboard:** animated layered interface with parallax, perspective and live message cards, available in the scene timeline.
- **Piper neural speech (optional):** on Windows with Python 3.12 x64, double-click `INSTALL_PIPER.cmd`. The first installation requires internet to install Piper from PyPI and download the official Russian `ru_RU-dmitri-medium` voice. It runs in its own virtual environment; the main editor works without it. Open `START_EDITOR.cmd`, choose Piper under Voiceover and click Speak and sync. Or check Add Piper voice when rendering in the brief panel. Windows SAPI and audio import still work.
- **Captions:** turn on Show captions. Measured speech durations align the phrases; text groups within a phrase are approximate, not speech-recognition word timestamps. Imported voice is not automatically transcribed.
- Piper is available separately under GPL-3.0; the engine's own source is MIT. See [Piper](https://github.com/OHF-Voice/piper1-gpl) and [Dmitri model](https://huggingface.co/rhasspy/piper-voices/tree/main/ru/ru_RU/dmitri/medium). No paid API is required. Internet is not needed after successful setup.
- A real Piper voice and a full 1080×1920 CPU render were tested on Linux. Windows setup requires a local test; the core editor has Windows smoke tests.

## Local editor

- Edit the scenario in Russian or English, choose the scene label language, add or delete messages and set their appearance times.
- **Scene timeline:** select the start time, layout, palette and transition for up to 24 scenes in one reel. Use Auto montage to build a multi-scene plan from the message timing.
- Layouts: Floating Phone, Kinetic Type, Workflow, Chat, Legacy, projected 3D message cube, animated illustrated robot, and imported photo/video. The 3D cube uses perspective projection and lit polygon faces on the CPU; it does not need a GPU.
- **Local media:** import JPG/PNG and supported video files up to 80 MB. Video is normalized to 15 fps, uses at most the first 15 seconds, loops as needed, and is muted. Import WAV/MP3 as a narration track; its timing is manual.
- **Optional Windows voice:** if a matching offline Russian or English System.Speech/SAPI voice is installed, synthesize the dialogue and final text locally. Measured audio durations retime message starts, the end card and the scene timeline. This does not provide lip sync or a guaranteed natural voice. Use your own voice recording if no matching voice is installed. No voice API or paid credits are used.
- Choose the color palette separately: Tech, Neon or Warm Studio. Legacy keeps its original colors. The phone mockup is rendered as 2.5D layers on the CPU; it does not require a 3D engine.
- Preview any frame, including the final card, before rendering.
- Layouts use cached gradients, soft shadows, styled chat bubbles, typing indicators, smooth scrolling and animated result cards. The same CPU renderer and dependencies are used.
- Import and export scenario JSON files; play the rendered video in the browser and download it.
- The editor server listens on localhost only. No account, external API or internet connection is needed after dependencies have been installed. Save both the scenario and video before closing the editor: its render files are temporary. Imported media and generated voice clips are stored in the local `assets/` directory next to the executable scripts. Keep that folder with your JSON; it is not embedded in the JSON file. The folder is ignored by Git.
- The command-line renderer is still available via `START.cmd` or `render.py`.

For version 0.2.0, the editor HTTP API and full MP4 render/download passed on Linux. On 2026-12-31, the maintainer also tested the offline launcher and editor in a browser on a Windows HONOR laptop: the preview opened, an MP4 was rendered and downloaded, and the returned file passed decoding and verification (444 frames, 1080 × 1920, 30 fps, 14.8 seconds, H.264 + AAC, notification cues present).

The 0.3.0 graphics update passed nine automated tests and a full render-and-decode smoke test on Linux; the maintainer subsequently reported it working on the HONOR laptop.

The 0.4.0 update passed 14 automated tests on Linux, including all new layouts, all palettes, compatibility with existing scripts and the editor HTTP API. The maintainer subsequently reported version 0.4.0 working on Windows.

Version 0.5.0 passed 19 automated tests on Linux, rendered the five-scene demo (444 frames), and separately verified image import, video decoding/rendering, audio mixing and timing calculations. Windows SAPI synthesis requires a hands-on Windows test with a matching installed voice.

## Verified demo (0.1.1)

On Windows 11 x64 using Python 3.12.10, the maintainer's laptop completed all three unit tests and the render-and-decode smoke test on 2026-12-31. The 14.8-second demo produced 444 frames at 1080 × 1920, 30 fps, with audio cues verified. The smoke test took 20.5 seconds, excluding installation. A Linux x64 smoke test also passed (35.5 seconds). These are individual runs, not performance guarantees.

## Проверка Windows / Windows smoke test

Распакуйте в новую папку. Нужен Python 3.12 x64 с py или python в PATH и интернет при первом запуске. Запустите CHECK_WINDOWS.cmd двойным щелчком. Дождитесь PASS или FAIL. В папке появится CHECK.txt. При успехе откроется check-demo.mp4. Сверьте текст и звуки. При ошибке проверьте журнал перед отправкой: он может содержать локальные пути. Проверка перезаписывает только свои отчёт и тестовый ролик, не reel.mp4. Не редактируйте demo.json до первой проверки.

Run CHECK_WINDOWS.cmd from a clean extracted folder. It creates a local virtual environment, installs wheels, runs tests, renders the demo and checks frame count, dimensions, fps, picture change, audio length and cue presence. See CHECK.txt. The Windows workflow runs the same command with --ci to skip player and pause. On Linux run .venv/bin/python check_engine.py after setup.

Render a scripted chat and a summary card as a portrait MP4. A single JSON timeline drives animated messages and synthesized notification sounds. The command-line renderer does not require a browser. Neither mode requires a dedicated GPU, API keys or paid services. No AI video generation or live messaging; local voiceover is optional; scene labels can be Russian or English. The demo is fictional.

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
    .venv/bin/python editor.py

## Edit demo.json

- layout: optional `chat` (default for existing JSON), `phone`, `kinetic`, `flow`, `classic`, `mesh`, `character`, `glass`, or `media`.
- scenes: optional ordered array of `{at, layout, style, transition}` (0 start, at least 0.5 s apart, max 24); transition is `cut`, `fade` or `slide`. Media scenes also need an `asset` ID from the local import folder. The built-in demo uses five scene types.
- voice: optional array of `{asset, at}` for local, normalized audio clips. The editor can create this array using Windows speech synthesis or an imported recording.
- style: optional color palette `tech` (default), `neon`, or `studio`. Old `style: classic` JSON is still supported; the legacy layout retains its original colors.
- title, accent: two headline lines. channel: conversation label. language: optional `ru` (default) or `en` for scene labels.
- messages: chronological array. at = seconds, me = true for a business reply (right), false for a customer (left), t = message. Space starts by ≥0.5 s. Max six wrapped lines per bubble. Old messages scroll away.
- finish: start of the final card, at least one second after the last message. summary, result: headline lines. details: 1–3 short strings. cta: closing line.
- duration: total seconds, at least two after finish, up to 90. Output: 1080×1920, 30 fps, H.264 + AAC. Existing target is replaced only after successful encoding.
- Use short printable labels, no emoji or line breaks. Fonts vary by OS. Check text fit and read the full preview before posting.

- caption_enabled: optional boolean. captions: optional ordered list of {start, end, text}; generated from speech clips by the voice engine.

## Feedback and development

[Open an issue](https://github.com/Dima0813/udartsev-reels-engine/issues/new/choose) using the bug report or first-render template. Report the OS, Python version, anonymized JSON and expected vs. actual result. Add a regression test when changing layout or timing. Do not include real customer conversations or credentials.

MIT for the project source. Pillow and imageio-ffmpeg (including its supplied FFmpeg) are installed separately under their own licenses. System fonts and binaries are not bundled.



