# SunoDoc — सुनो, समझो 📄

> Your Document Speaks Hindi — Gradio × HuggingFace Build Small Hackathon

---

## What it does

Your parent receives a bank letter or government notice in English.
They photograph it. SunoDoc reads it, explains it in **simple Hindi** (3 bullets),
and **reads it aloud**. They can ask follow-up questions by voice.

**Everything runs locally. No internet. No data leaves your device.**

---

## Setup (Windows)

### Prerequisites
- Python 3.10 or 3.11 ([python.org](https://python.org))
- ~6 GB free RAM
- ~8 GB free disk (for models)

### Step-by-step

```
# 1. Check your GPU (read the output!)
python check_gpu.py

# 2. Run setup (installs all packages + asks which GPU build)
setup.bat

# 3. Download models (~5 GB one-time download)
python download_model.py

# 4. Run the app!
python app.py
```

App opens at: http://localhost:7860

---

## Architecture

```
Photo of document
      │
      ▼
Qwen2.5-VL-7B-Instruct (llama.cpp / GGUF, local)
      │   Vision + Language model
      │   Explains document in Hindi (3 bullet points)
      ▼
Coqui TTS — tts_models/hi/fairseq/vits
      │   Hindi text → Hindi audio
      ▼
Gradio audio player

Hindi voice question (microphone)
      │
      ▼
Whisper small (pywhispercpp, local)
      │   Hindi audio → Hindi text
      ▼
Qwen2.5-VL-7B (same model, follow-up answer)
      ▼
Coqui TTS → audio response
```

---

## Tech Stack

| Tool | Purpose | License |
|------|---------|---------|
| Gradio | UI framework | Apache 2.0 |
| llama-cpp-python | Local LLM inference | MIT |
| Qwen2.5-VL-7B GGUF | Vision + language model | Apache 2.0 |
| Coqui TTS | Hindi offline TTS | MPL 2.0 |
| pywhispercpp | Hindi voice input | MIT |

**Total API cost: $0**

---

## Badges

| Badge | Status |
|-------|--------|
| 🔌 Off the Grid | ✅ Coqui + llama.cpp + Whisper — zero cloud |
| 🦙 Llama Champion | ✅ llama-cpp-python backend |
| 🎨 Off-Brand | ✅ Custom saffron CSS theme |
| 📓 Field Notes | Write LinkedIn post after building |

---

## Build Schedule

| Day | Task |
|-----|------|
| Day 1 (May 29) | Core pipeline — image → Hindi text + audio ✅ |
| Day 2 | Test with real document, fix edge cases |
| Day 3 | Voice input follow-up (Whisper) |
| Day 4 | UI polish, mobile-friendly |
| Day 5 | Test with actual parent |
| Day 6 | Deploy to HuggingFace Space |
| Day 7 | Demo video + submit |
