 # AI Wellness Companion

A full-stack conversational AI platform for mental
wellness support — featuring NLP chatbot, voice
interaction, emotional state tracking, and session
history dashboard.

---

## What It Does

- Conversational mental wellness support via Llama 3.2
- Intent classification with confidence scoring
- Context window management with conversation summarization
- Multilingual support — 15 languages including Arabic and Urdu
- Ambient sound player for relaxation during sessions
- Session history and emotional state tracking
- Light and dark mode UI

---

## How It Works

User message → Intent classifier detects context →
Llama 3.2 generates empathetic, structured response →
Session memory updated with sliding window management.

When conversation exceeds 8 exchanges, older context
is automatically summarized to maintain coherence
without hitting token limits.

---

## Tech Stack

Python · Streamlit · Ollama · Llama 3.2 · REST API

---

## Setup

1. Install Ollama from ollama.ai and pull the model:

```bash
ollama pull llama3.2
```

2. Install dependencies:

```bash
pip install streamlit requests
```

3. Run the app:

```bash
streamlit run wellness_chatbot.py
```

---

## Features

- 15 supported languages
- Ambient music player with 4 sound options
- Intent classification at 30% and 50% confidence thresholds
- Rolling conversation memory with auto-summarization
- Single-file deployment — no database or server setup

---

## Status

Completed · 2025
Deployed and demonstrated in live hackathon environment
