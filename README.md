<p align="center">
  <img src="docs/banner.png" width="640" alt="Skyfall — Your desktop, by voice or text.">
</p>

# Skyfall — Open-Source Alternative to OpenAI Skydive

**Skyfall** is a free AI desktop agent for **Windows, macOS, and Linux**. Tell it what to do by voice or text — it can open apps, point to buttons, click, scroll, and type across windows. Stream your screen with **Gemini Live**, connect **ChatGPT / OpenAI / OpenRouter / DeepSeek**, or run **100% offline with Ollama and Whisper**.

[![Build and test](https://github.com/virahitvin8/skyfall/actions/workflows/ci.yml/badge.svg)](https://github.com/virahitvin8/skyfall/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/virahitvin8/skyfall?color=2768ed&label=download)](https://github.com/virahitvin8/skyfall/releases)
[![MIT license](https://img.shields.io/badge/license-MIT-1767d6)](LICENSE)

## Download

Check the [Skyfall Releases](https://github.com/virahitvin8/skyfall/releases) page for pre-built installers and archives:

| Platform | Package | Notes |
| --- | --- | --- |
| **macOS** (Apple Silicon) | `Skyfall-*-mac-arm64.dmg` / `.zip` | Drag Skyfall to Applications and allow Microphone + Accessibility permissions. |
| **Windows** (x64) | `Skyfall-*-win-x64-Setup.exe` / `.zip` | Run Setup or extract the ZIP and launch `Skyfall.exe`. |
| **Linux** (x64) | `Skyfall-*-linux-x64.AppImage` / `.tar.gz` | Install `xdotool` on X11 (or `grim`, `wtype`, `wlrctl` on Wayland/Hyprland). |

## Quick Start

1. **Try local commands without an API key:** Choose **Skip for now** and type `label Hello` or `open downloads` in the **Chat with Skyfall…** bar.
2. **Two-way voice + live screen (Gemini Live):** Open **Settings → Connection**, select **Gemini Live · Google AI Studio** (`gemini-4-live`), and enter a Google Gemini API key.
3. **100% offline local AI (Ollama + Whisper):**
   - Start [Ollama](https://ollama.com/) and pull a vision model: `ollama pull qwen3-vl:2b-instruct`
   - Run `whisper-server` on `127.0.0.1:8178` (bundled automatically on macOS and Windows; see [local setup guide](docs/local.md) for Linux).

## Supported Connections

| Provider | How it works |
| --- | --- |
| **Gemini Live · Google AI Studio** | Streams live microphone audio and screen video (`gemini-4-live`) for two-way voice conversation. |
| **ChatGPT subscription · Codex** | Uses Codex CLI login with optional local Whisper speech. |
| **OpenAI API · Realtime** | Streams audio and screenshots (`gpt-realtime-2.1`). |
| **OpenAI-compatible API** | Connects to any local or custom `/v1/chat/completions` gateway. |
| **OpenRouter / Vercel AI Gateway / DeepSeek / TrustedRouter** | Cloud vision + tool-calling models on demand. |
| **Ollama / MonstarX Studio / MiniCPM Live** | Local, offline screen understanding and control. |

## Build from Source

```bash
git clone https://github.com/virahitvin8/skyfall.git
cd skyfall
npm ci
npm start
```

To run tests and formatting checks:

```bash
npm run check
```

To package for Linux:

```bash
npm run dist:linux
```

## Credits & License

- **Upstream Foundation:** Built from [Opensky](https://github.com/saadkamal/opensky) (MIT License) by Saad Kamal and contributors.
- **Inspiration:** Inspired by OpenAI Skydive's live voice-and-screen desktop workflow.
- **Local AI Engines:** Powered by [Ollama](https://ollama.com/) and [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (MIT License).

Licensed under the **MIT License** — see [LICENSE](LICENSE).
