# SPARK — Smart Placement Assessment & Recruitment Kit

SPARK is an AI-powered placement preparation platform that combines video resume coaching, multi-agent group discussion simulation, and adaptive mock interviews in a single Flask application.

Designed for students and job seekers, it provides a practical environment to improve self-introduction, communication, interview answers, and preparation for campus recruitment. SPARK supports both cloud AI services and locally hosted models, with offline speech and camera-coaching capabilities after initial setup.

## Modules at a glance

| Module | Purpose | Route |
| --- | --- | --- |
| Video Resume Coach | Record or upload a video and receive transcript-based feedback with live delivery cues | `/` |
| Group Discussion Simulator | Participate in or observe a discussion with configurable AI participants | `/gd/` |
| Mock Interview | Practise resume- or job-description-based questions and receive a structured report | `/mock-interview/` |

## 1. Video Resume Coach

- Guided video-resume recording with target-role input and automatically advancing prompts.
- Webcam and microphone capture using browser media APIs.
- Live posture, eye-contact and lighting cues during camera preview; pose and face tracking use MediaPipe in the browser.
- Video uploads in MP4, WebM, MOV and M4V formats (100 MB request limit).
- Automatic speech transcription through local faster-whisper when installed, with optional OpenAI Whisper fallback.
- Manual transcript entry when automatic transcription is unavailable.
- Transcript-based feedback with a score, strengths, improvement suggestions, and a sample script.
- AI evaluation using OpenAI or LM Studio, with an explicitly labelled basic rubric when neither is available.

The live camera cues are for practice; they are not part of a validated video-quality or personality assessment. Uploaded videos used for review are removed after processing.

## 2. Multi-Agent Group Discussion Simulator

SPARK simulates campus-style discussions with configurable AI agents. Students can join a conversation or observe how different participants construct and respond to arguments.

### Features

- Choose a built-in topic or enter a custom one.
- Select between 2 and 8 AI participants, with four default personas.
- Customise participant personalities and discussion length.
- Join mode: speak, type a response, or pass a turn.
- Watch mode: observe a discussion among AI participants.
- Randomised opening order and simulated debate positions.
- Floor management that prioritises addressed participants and balances speaking opportunities.
- Automatic model/provider assignment and fallback when a provider fails.
- Voice input and individual spoken replies using local speech models or browser speech APIs.
- A participation report after completing a joined discussion, with five dimensions scored out of 20 and actionable suggestions.

### Default personas

| Participant | Role | Discussion style |
| --- | --- | --- |
| Rohan | Dominator | Presents strong opinions and challenges competing positions |
| Priya | Analyst | Uses examples, reasoning and evidence |
| Arjun | Devil's advocate | Questions assumptions and introduces counterarguments |
| Meera | Consensus builder | Connects ideas, seeks common ground and summarises |

When both Rohan and Arjun are included, their assigned stances are opposite.

### Discussion flow

1. **Opening:** Participants give opening statements in random order. In join mode, the student receives a slot.
2. **Discussion:** An agent opens the floor. The student speaks or passes, followed by AI responses. Watch mode proceeds through AI turns.
3. **Conclusion:** The student may conclude; otherwise the designated AI participant concludes.
4. **Review:** Joined discussions produce a participation report using AI feedback or a basic fallback rubric.

## 3. Adaptive Mock Interview

The mock interview module uses the candidate's resume or a job description to create a personalised practice session.

### Features

- Upload a PDF, DOCX, TXT or Markdown document (up to 5 MB), or paste its text.
- Configure target role, experience level and interview difficulty.
- Generate contextual interview questions using an LM Studio chat model.
- Ask answer-specific follow-up questions when the model is available; use guided questions otherwise.
- Answer by typing or speaking, then review the transcript before submitting.
- Read questions aloud with local Kokoro voices or available browser speech synthesis.
- Deliberate thinking-time control with a visible timer.
- Optional webcam-based attention coaching with browser-side face-landmark analysis.
- Final practice report featuring a score, strengths, improvements, and a four-part breakdown.

### Evaluation

| Dimension | Maximum points in the fallback rubric |
| --- | ---: |
| Answer coverage | 30 |
| Depth and examples | 25 |
| Clarity and structure | 25 |
| Role preparation | 20 |
| **Total** | **100** |

The system attempts local model evaluation when LM Studio is available and falls back to the built-in scoring rubric otherwise. Camera analysis remains in the browser; attention observations are submitted as derived cues for feedback, not raw webcam footage. Intentional thinking time is treated separately from sustained look-away patterns.

**SPARK does not use attention cues to infer cheating, honesty or suitability for employment.** All scores are practice feedback, not validated recruitment decisions.

## AI providers and fallback

SPARK separates provider integration from application logic so it can use different AI backends.

| Provider | Configuration |
| --- | --- |
| OpenAI | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| Google Gemini | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Groq | `GROQ_API_KEY`, `GROQ_MODEL` |
| NVIDIA | `NVIDIA_API_KEY`, `NVIDIA_MODEL` |
| OpenRouter | `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` |
| LM Studio | `LM_STUDIO_URL`, `LM_STUDIO_MODEL` |
| Ollama | `OLLAMA_URL` (optional `OLLAMA_MODEL`) |

Provider support is module-specific:

- **Group discussion:** configured cloud providers, LM Studio and Ollama, with automatic fallback and clearly labelled scripted demo responses as a last resort.
- **Video resume feedback:** OpenAI or LM Studio, followed by the basic rubric.
- **Video transcription:** faster-whisper locally, optional OpenAI Whisper, or manual transcript entry.
- **Mock interview:** LM Studio for question generation and evaluation; guided questions and rubric if the local model is unavailable.

Set `PREFER_LOCAL=1` to prioritise local AI for the video resume evaluator and group discussion. To keep those modules strictly local, leave the cloud API keys unset; local preference alone does not disable cloud fallback.

## Architecture

```mermaid
flowchart TD
    U[Student / Job seeker] --> B[Browser workspace]
    B --> F[Flask backend]
    F --> V[Video resume coach]
    F --> G[Group discussion engine]
    F --> M[Mock interview engine]
    G --> R[Provider routing]
    R --> C[Configured cloud AI providers]
    R --> L[LM Studio / Ollama]
    V --> E[OpenAI / LM Studio / rubric]
    M --> Q[LM Studio / guided rubric]
    V --> W[Local faster-whisper]
    G --> W
    M --> W
    G --> T[Local Kokoro TTS]
    M --> T
    B --> P[Browser-side MediaPipe coaching]
```

## Technology stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Jinja templates |
| AI | LLM provider adapters, persona prompts, local model inference |
| Speech recognition | faster-whisper, optional OpenAI Whisper |
| Text-to-speech | Kokoro ONNX, browser speech synthesis |
| Computer vision | MediaPipe Face and Pose Landmarkers |
| Document processing | pypdf, Python standard library for DOCX and text |
| Media processing | FFmpeg and ffprobe |
| Deployment | Docker, Docker Compose |
| Testing | Python unittest-based routing and scoring tests |

## Getting started

### Prerequisites

- Python 3.10–3.13 recommended (Python 3.11 is used in the Docker image).
- Git and a supported browser such as Chrome or Edge.
- FFmpeg and ffprobe on your PATH for automatic video validation and audio extraction.
- Internet for dependency installation and the initial offline model downloads.
- Optional: LM Studio, Ollama, or API credentials for the desired provider.

### Install locally

Clone the repository:

```bash
git clone https://github.com/Kajal-lakra/SPARK.git
cd SPARK
```

Create a virtual environment.

**Windows PowerShell**

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local environment file if configuring providers.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux**

```bash
cp .env.example .env
```

Edit `.env` with the provider settings you need. Keep actual API keys private.

Start SPARK:

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Allow camera and microphone permissions as needed. Browser media access requires localhost or HTTPS.

## Local AI and offline setup

### LM Studio

1. Download a compatible chat model in LM Studio and load it.
2. Start its local API server (default port 1234).
3. Configure the following settings in `.env` if needed:

```dotenv
LM_STUDIO_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=
PREFER_LOCAL=1
```

Leave `LM_STUDIO_MODEL` empty to let SPARK attempt model selection. A context length of at least 8192 is recommended for video resume review. Performance depends on the selected model and available hardware.

Use `python check_lmstudio.py` to help diagnose local model connectivity.

### Offline speech and camera coaching

After installing dependencies, run once while connected to the internet:

```bash
python setup_offline.py
```

The setup script downloads these resources into `vendor/`:

- MediaPipe vision runtime and pose/face landmark models.
- faster-whisper speech-recognition model (default: `base.en`; configurable via `WHISPER_MODEL`).
- Kokoro ONNX speech synthesis model and voice assets.

The model files are intentionally not included in Git. With these assets and a running local LLM, the core practice features can run without cloud API calls. Browser speech-recognition and CDN fallbacks may require internet; external fonts and cloud providers also require connectivity. Kokoro is supported by the project dependency configuration on Python versions below 3.14.

### Docker

With Docker and a recent Docker Compose installation:

```bash
docker compose up -d --build
```

Then open [http://localhost:5000](http://localhost:5000).

The build installs FFmpeg, Python dependencies and offline speech and vision assets. It requires internet during setup and sufficient storage for the downloaded models.

The Compose configuration points LM Studio and Ollama requests to the host machine:

- LM Studio: `http://host.docker.internal:1234/v1`
- Ollama: `http://host.docker.internal:11434`

Start the required local model server separately and make sure it is reachable from the container.

To stop SPARK:

```bash
docker compose down
```

## Practice without an API key

- **Video Resume:** enter a transcript manually or use offline Whisper, then receive basic rubric feedback or LM Studio feedback.
- **Group Discussion:** use a locally hosted model or observe clearly labelled scripted demo responses.
- **Mock Interview:** use LM Studio for adaptive questions and evaluation, or use guided questions and rubric-based feedback.

A cloud subscription is not required for these local or basic modes.

## Repository structure

```text
SPARK/
├── app.py                  # Flask entry point and video resume module
├── config/
│   └── provider_config.py  # AI provider configuration
├── gd/                     # Personas, routing, turns, sessions and GD reports
├── mock/
│   └── routes.py           # Mock interview API, questions and evaluation
├── providers/              # Cloud/local AI, speech recognition and TTS adapters
├── static/
│   ├── css/                # Workspace and module styling
│   └── js/                 # Recording, discussion and interview interaction
├── templates/              # Flask HTML templates
├── tests/                  # Routing and scoring tests
├── uploads/                # Temporary video upload directory
├── setup_offline.py         # Download local speech and vision assets
├── check_lmstudio.py        # Local model connectivity utility
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Testing

Run the included tests after installing the dependencies:

```bash
python -m unittest discover -s tests -v
```

The included tests cover provider distribution, discussion flow, fallback routing, local-model priority and basic scoring. Manual browser testing is still needed for camera permissions, recordings, spoken responses and model integration.

## Privacy and current limitations

- SPARK is a development-stage practice application, not a production hiring or assessment system.
- Scores are generated by LLMs or heuristic rubrics. They are not independently validated and may vary.
- Video resume scoring primarily evaluates transcript content. Live camera cues provide coaching rather than validated body-language scores.
- GD and mock interview sessions are stored in server memory and are lost when the server restarts.
- Resume documents are parsed locally and are not saved as uploaded files. Extracted text and interview answers remain in the in-memory session.
- Optional cloud AI services receive relevant audio or text. Browser speech recognition may also use an external service. Use these features with informed consent.
- Production deployment requires authentication, request protection, secure secrets, retention controls, HTTPS, rate limits, session isolation and additional testing. Do not expose Flask's development or debug server to the public internet.

## Project status

SPARK is an active three-module placement preparation prototype. The current implementation focuses on interactive practice, multi-provider AI routing, offline-ready speech processing, and explainable feedback rather than automated recruitment decisions.
