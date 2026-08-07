# Premium Local-First Offline Windows Music Player

A high-fidelity, 100% offline-first music player for Windows 10 & 11, blending the architecture of Apple Music with the fluid UX of Spotify.

## Features

- **Audio Engine**: Gapless playback, WASAPI/ASIO support, 10-band EQ, ReplayGain normalization
- **Local Database**: SQLite-backed library with async filesystem watching
- **Smart Intelligence**: Offline mix generation, smart playlists, listening analytics
- **Windows Integration**: SMTC hooks, global hotkeys, taskbar extensions, Discord RPC

## Architecture

```
src/
├── audio/          # Audio engine, DSP, gapless playback
├── database/       # SQLite schema, tag parsing, filesystem watcher
├── ui/             # WinUI 3 interface components
├── intelligence/   # Smart mixes, auto-queue, analytics
├── os_integration/ # SMTC, global hotkeys, taskbar, Discord RPC
└── utils/          # Helpers, caching, logging
```

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run: `python src/main.py`

## License

MIT
