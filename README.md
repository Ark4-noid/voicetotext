# voicetotext

Django API that transcribes audio to text using **OpenAI Whisper**, post-processes the transcript with **Google Gemini**, and exports the result to PDF.

## What it does
- Accepts an audio upload (any format → auto-converted to WAV via `pydub`)
- Transcribes locally with **Whisper**
- Cleans / structures the transcript with **Gemini**
- Exports the final transcript to PDF (`fpdf`)

## Stack
Python · Django · OpenAI Whisper · Google Generative AI (Gemini) · pydub · fpdf

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` (never commit it):

```
SECRET_KEY=your-django-secret
GEMINI_API_KEY=your-gemini-key
```

Then:

```bash
python manage.py migrate
python manage.py runserver
```

> Requires **ffmpeg** installed on the system for audio conversion.
> This repository contains the Django backend/API; the frontend is maintained separately.
