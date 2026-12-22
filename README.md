# SPARK: Video Resume Coach + Group Discussion

A Flask MVP that guides a user through recording a short video resume, accepts an uploaded/recorded video, and produces transcript-based coaching feedback. It supports an optional OpenAI integration for Whisper transcription and LLM feedback. Without an API key, the app uses a transparent local rubric and a manually supplied transcript.

## Features
- Guided video-resume structure and target-role input; prompts advance automatically while recording
- Live posture, eye-contact and lighting coaching during camera preview (runs in the browser; posture and eye contact download MediaPipe from jsDelivr and Google Storage, so they need internet)
- Webcam and microphone recording in the browser using `getUserMedia` and `MediaRecorder`
- Video upload (MP4, WebM, MOV, M4V; 100 MB maximum)
- Optional Whisper transcription using the OpenAI API (requires FFmpeg and `OPENAI_API_KEY`)
- Optional LLM feedback using `gpt-4o-mini` (requires `OPENAI_API_KEY`)
- Fallback transcript rubric if no API key is configured
- Feedback report with score, strengths, improvement suggestions and a sample script
- Uploaded video is deleted after processing in this demo; transcript is not persisted

## Group Discussion (GD) Simulator

Open `http://127.0.0.1:5000/gd`. Four AI participants hold a campus-style group discussion, and the student can join in or just watch.

**Participants** (each is the same kind of LLM call with a different persona prompt):

| Agent | Role | Behaviour |
|---|---|---|
| Rohan | The dominator | Pushes one strong position, rarely concedes |
| Priya | The analyst | Backs points with data, examples, frameworks |
| Arjun | The devil's advocate | Questions whatever the group agrees on |
| Meera | The consensus builder | Connects points, finds middle ground, concludes |

Sides (for/against) are random each round; Rohan and Arjun always take opposite sides.

**Flow (Join mode)**
1. **Opening statements** in a random order; the student gets a random slot.
2. **Discussion rounds**: one agent opens the floor, then each round the student speaks or passes, and 2 agents react. Anyone the student names answers first; otherwise whoever has waited longest (see `gd/floor.py`).
3. **Conclusion**: the student concludes, or passes and Meera concludes.

**Just watch mode** runs the same GD with the four agents only.

**Voice (browser-based, free)**
- 🎤 *Speak aloud*: speech-to-text with the browser's Web Speech API (Chrome or Edge; needs internet, as Chrome sends audio to Google's speech service).
- 🔊 *Voices on/off*: each agent's turn is read aloud with its own voice, pitch and speed (`speechSynthesis`); the next speaker waits until the voice finishes.

**Choosing the AI** (automatic)

Add any of `OPENAI_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`, `OPENROUTER_API_KEY` to `.env` and restart. Participants are spread across the configured providers. If one fails, the others are tried, then Ollama (if running), then clearly labelled demo lines. Each provider's model can be changed with its `*_MODEL` setting (see `.env.example`).

The video resume review uses only `OPENAI_API_KEY`.

**GD files**

```
gd/personas.py   the 4 agents: personality, colour, preferred model
gd/topics.py     built-in GD topics
gd/llm.py        provider routing and fallback (see providers/ and config/)
gd/agents.py     builds each agent's prompt and cleans up the reply
gd/floor.py      floor manager: who speaks next
gd/session.py    the GD flow: opening -> discussion rounds -> conclusion
gd/routes.py     /gd page and JSON API: /gd/start, /gd/step, /gd/speak
gd/report.py     placeholder for the participation report (next step)
templates/gd.html, static/js/gd.js, static/css/gd.css   the GD page
```

**Notes**
- GD sessions are kept in server memory, so they are lost when the server restarts (including debug auto-reload).
- In Docker, `OLLAMA_URL` is set to `http://host.docker.internal:11434` so the container can reach Ollama on the host computer.
- Not built yet: the participation report and AI feedback on the student's points.

## Run locally

1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Optional setup: copy `.env.example` to `.env` and fill it in. The app loads it automatically and prints whether it found it. Set `FLASK_DEBUG=1` for auto-reload while developing. Install FFmpeg and ensure `ffmpeg` is on PATH for automatic audio extraction/transcription.
6. Start the app:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in Chrome or Edge. Webcam access requires localhost or HTTPS.

## Demo without an API key
- Run the app normally.
- Enable the camera and record a short video, or upload a video.
- Paste the spoken transcript into the transcript field.
- Submit to receive feedback from the built-in rubric.

## Important limitations
- The current MVP evaluates transcript content only. It does not yet score facial expression, eye contact, body language, audio quality, or video quality.
- The local fallback score is a simple demonstration rubric, not a validated assessment.
- The optional OpenAI transcription and LLM features send audio/transcript data to the configured API provider. Obtain user consent before using them and review the provider's current data policy.
- For production, add authentication, CSRF protection, secure secret management, persistent storage with retention controls, HTTPS, rate limiting, and tests. Do not deploy Flask's debug server publicly.
