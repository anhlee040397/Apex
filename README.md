# APEX — Autonomous Personal Executive Experience

A voice-first AI executive assistant. Wakes on phrase or double-clap,
thinks with Claude, speaks with ElevenLabs, falls back gracefully when
anything is offline.

## Stack
- **Brain** — Anthropic Claude (`claude-sonnet-4-6` by default)
- **Voice** — ElevenLabs streaming TTS, with `pyttsx3` offline fallback
- **Ears** — `sounddevice` + `SpeechRecognition` (pocketsphinx offline, Google online)
- **Triggers** — three wake phrases + double-clap hardware pattern
- **Extras** — VLC music launcher, Matrix screensaver, morning brief, agent registry

## Quick start

```bash
# 1. Python 3.11+
python --version

# 2. Install deps
pip install -r requirements.txt
# macOS audio prerequisite:
#   brew install portaudio && pip install pyaudio
# Windows pyaudio fallback:
#   pip install pipwin && pipwin install pyaudio

# 3. Configure
cp .env.example .env
# edit .env, paste in ANTHROPIC_API_KEY and ELEVENLABS_API_KEY

# 4. Smoke test
python apex_hello.py
```

You should see APEX print a greeting and hear it spoken aloud.

## Running the full system

```bash
python apex.py
```

APEX greets you, then listens forever. Trigger phrases:

| Phrase             | Mode                                       |
|--------------------|--------------------------------------------|
| `Wake up APEX`     | Full launch — music + greeting + chat loop |
| `Hey APEX`         | Chat only                                  |
| `Goodnight APEX`   | Stop music, start Matrix screensaver       |

Double-clap = enter chat mode (configurable via `APEX_DOUBLE_CLAP_ENABLED`).

Inside a chat session say **"stop"**, **"goodbye"**, or **"that's all"** to dismiss APEX.

## Other modes

```bash
python apex.py --once                                # one stdin turn
python apex.py --brief                               # morning brief, spoken
python apex.py --agent finance "What's our runway?"  # one-shot specialist
python apex.py --agent strategy "Stress-test the H2 roadmap."
```

Agents: `finance`, `sales`, `ops`, `content`, `strategy`.

## Project layout

```
.
├── apex.py                # main entry point
├── apex_hello.py          # quick-start smoke test
├── config.py              # env-driven settings
├── apex/
│   ├── brain.py           # Claude + rolling conversation memory
│   ├── voice.py           # ElevenLabs + pyttsx3 fallback
│   ├── wake_word.py       # rolling-buffer phrase detection
│   ├── clap_detector.py   # double-clap hardware pattern
│   ├── conversation.py    # interactive voice loop
│   ├── triggers.py        # wake-event router
│   ├── music.py           # VLC scene launcher
│   ├── screensaver.py     # Matrix terminal effect
│   ├── morning_brief.py   # calendar + weather + biometrics composer
│   └── utils.py
└── agents/
    ├── base.py
    ├── finance.py / sales.py / ops.py / content.py / strategy.py
```

## Tuning

| Knob                       | Where                                     | Default |
|----------------------------|-------------------------------------------|---------|
| Wake-word match threshold  | `APEX_WAKE_THRESHOLD` in `.env`           | `0.55`  |
| Microphone device index    | `APEX_MIC_DEVICE_INDEX`                   | auto    |
| Disable double-clap        | `APEX_DOUBLE_CLAP_ENABLED=false`          | `true`  |
| Voice                      | `APEX_VOICE`                              | `Adam`  |
| Model                      | `APEX_MODEL`                              | `claude-sonnet-4-6` |

Find your microphone index with:

```python
import sounddevice as sd; print(sd.query_devices())
```

## Troubleshooting

- **No audio output**: confirm speakers aren't muted; try `python apex_hello.py` first.
- **`pyaudio` install fails on Windows**: `pip install pipwin && pipwin install pyaudio`.
- **`pyaudio` on macOS**: `brew install portaudio` then `pip install pyaudio`.
- **Wake words never trigger**: lower `APEX_WAKE_THRESHOLD`, set `APEX_MIC_DEVICE_INDEX`, prefer a USB condenser mic.
- **ElevenLabs 401/quota**: APEX automatically falls back to `pyttsx3`. Refresh your key or upgrade your tier.

## Roadmap (post-v1)

- PWA UI (browser + iOS home-screen install)
- n8n automation layer for 24/7 workflows
- WHOOP biometrics piped into the morning brief
- API-key rotation + PIN auth + anomaly detection
- Real Google Calendar / task-manager bindings inside `morning_brief.py`
