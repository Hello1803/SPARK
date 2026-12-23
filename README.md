# SPARK
### Smart Placement Assessment & Recruitment Kit

SPARK is an AI-powered placement preparation platform built with Python and Flask. It brings together three practice modules in a unified workspace: a Video Resume Coach, a multi-agent Group Discussion Simulator, and an Adaptive Mock Interview. It supports configurable cloud AI providers, locally hosted language models, and offline speech and camera-coaching components after initial setup.

The application is designed to help candidates practise presenting themselves, communicating in group discussions, and answering role-relevant interview questions. Its feedback is intended for practice and self-improvement, not as a validated hiring decision.

---

## Modules

### 1. Video Resume Coach

Record a video introduction using the browser camera or upload an existing video.

**Features**
- Guided video-resume prompts that advance during recording.
- Browser-based live posture, eye-contact and lighting guidance.
- Webcam and microphone recording using browser media APIs.
- Video upload support for MP4, WebM, MOV and M4V files (up to 100 MB).
- Speech transcription using local Faster-Whisper when configured, or the OpenAI Whisper API as an optional fallback.
- Manual transcript submission when automatic transcription is unavailable.
- Transcript evaluation through OpenAI or LM Studio, with transparent fallback when neither is available.
- Interview-introduction feedback with a score, strengths, improvement suggestions and a suggested script.
- A basic transcript-based rubric when an AI feedback provider is unavailable.

The feedback evaluates the transcript. It does not claim to assess a candidate's actual speaking quality, accent, facial expression or body language.

### 2. Group Discussion Simulator

Practise a structured group discussion with AI participants, either by joining the discussion or observing it.

**Features**
- Join mode and watch-only mode.
- Built-in discussion topics and custom topic input.
- Four default AI personas: Rohan, Priya, Arjun and Meera.
- Advanced setup for 2–8 AI participants and optional custom personality prompts.
- Opening statements, discussion rounds and a conclusion.
- Randomised opening order, student turns, pass option, and participant responses.
- Floor management that prioritises agents addressed by the student and balances speaking opportunities.
- Automatic provider assignment and fallback when a provider fails.
- Optional browser speech input and text-to-speech.
- Optional offline speech-to-text with Faster-Whisper and offline voice generation with Kokoro.
- A participation report after a completed discussion that the student joined.

AI participants can use configured cloud providers or supported local model services. If no model service is available, the simulator can use clearly identified demo dialogue.

#### Default agent personas

| Agent | Role | Behaviour |
|---|---|---|
| Rohan | Dominator | Presents strong opinions and challenges competing positions |
| Priya | Analyst | Supports arguments with examples, evidence and reasoning |
| Arjun | Devil's advocate | Challenges assumptions and introduces counterarguments |
| Meera | Consensus builder | Connects arguments, seeks common ground and summarises |

When both Rohan and Arjun participate, their assigned stances are opposite.

#### Discussion flow

1. **Opening:** Participants give opening statements in random order; in join mode, the student receives a slot.
2. **Discussion:** In join mode, the student speaks or passes and AI agents respond. Watch mode runs the discussion among AI agents.
3. **Conclusion:** The student may conclude, or the designated AI participant concludes.
4. **Review:** A completed joined session generates a participation report across five dimensions, each scored out of 20, for a total of 100.

### 3. Adaptive Mock Interview

Practise an interview using a resume, job description or manually supplied context.

**Features**
- Accepts PDF, DOCX, TXT and Markdown source documents (up to 5 MB), or pasted text.
- Role, experience-level and difficulty configuration.
- Questions generated using a local model through LM Studio when available.
- Follow-up questions based on the candidate's previous answers.
- A thinking-time control with a visible timer.
- Spoken or typed answers, with transcript review before submission.
- Spoken questions using local Kokoro voices where available or browser speech synthesis.
- Browser webcam coaching using MediaPipe Face Landmarker.
- Final practice report with an overall score, score breakdown, strengths, improvement areas and per-answer review.

Camera analysis takes place in the browser; derived attention cues, such as sustained look-away episodes, are used for feedback rather than raw webcam footage. Intentional thinking time is treated separately. These cues do **not** identify cheating or establish that a candidate has behaved dishonestly.

#### Mock interview evaluation

| Dimension | Maximum points in the fallback rubric |
|---|---:|
| Answer coverage | 30 |
| Depth and examples | 25 |
| Clarity and structure | 25 |
| Role preparation | 20 |
| **Total** | **100** |

SPARK uses LM Studio for model-based evaluation when available and otherwise uses the built-in practice rubric. Scores are not validated measures of recruitment suitability.

---

## System Architecture

```mermaid
flowchart TD
    U[Student or job seeker] --> B[Browser workspace]
    B --> F[Flask backend]
    F --> V[Video Resume Coach]
    F --> G[Group Discussion Engine]
    F --> M[Mock Interview Engine]
    G --> R[Provider routing and fallback]
    R --> C[Cloud AI providers]
    R --> L[LM Studio or Ollama]
    V --> E[OpenAI or LM Studio or rubric]
    M --> Q[LM Studio or guided rubric]
    V --> W[Local Faster-Whisper]
    G --> W
    M --> W
    G --> T[Local Kokoro TTS]
    M --> T
    B --> P[Browser-side MediaPipe coaching]
```

---

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Browser media | `getUserMedia`, `MediaRecorder`, Web Speech API, SpeechSynthesis |
| AI providers | OpenAI, Google Gemini, Groq, NVIDIA, OpenRouter |
| Local model services | LM Studio, Ollama (where supported by the module) |
| Speech processing | Faster-Whisper, Kokoro ONNX |
| Browser-based vision | MediaPipe |
| Document processing | pypdf, Python ZIP/XML processing for DOCX |
| Media processing | FFmpeg, ffprobe |
| Deployment | Docker, Docker Compose |
| Testing | Python unittest |

---

## Project Structure

```text
SPARK/
├── app.py
├── config/
│   └── provider_config.py
├── gd/
│   ├── agents.py
│   ├── floor.py
│   ├── llm.py
│   ├── personas.py
│   ├── report.py
│   ├── routes.py
│   ├── session.py
│   └── topics.py
├── mock/
│   └── routes.py
├── providers/
│   ├── base.py
│   ├── gemini_provider.py
│   ├── groq_provider.py
│   ├── lmstudio_provider.py
│   ├── local_tts.py
│   ├── local_whisper.py
│   ├── nvidia_provider.py
│   ├── openai_provider.py
│   ├── openrouter_provider.py
│   └── provider_factory.py
├── templates/
│   ├── contact.html
│   ├── gd.html
│   ├── index.html
│   ├── mock_interview.html
│   └── result.html
├── static/
│   ├── css/
│   └── js/
├── tests/
│   └── test_routing.py
├── uploads/
├── setup_offline.py
├── check_lmstudio.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Getting Started

### Requirements

- Python 3.10–3.13 recommended (the Docker image uses Python 3.11).
- pip.
- A modern browser such as Chrome or Edge.
- FFmpeg available on `PATH` for video validation and audio extraction/transcription.
- Optional: API keys for cloud AI providers, or a locally running LM Studio/Ollama service.

### 1. Clone the repository

```bash
git clone https://github.com/Kajal-lakra/SPARK.git
cd SPARK
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example configuration:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Open `.env` and add the API keys and model settings you intend to use. You do not need to configure every provider.

Example:

```env
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-120b

GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash

NVIDIA_API_KEY=
NVIDIA_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b

OPENROUTER_API_KEY=
OPENROUTER_MODEL=openrouter/free

LM_STUDIO_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=
LM_API_TOKEN=

OLLAMA_URL=http://localhost:11434
PREFER_LOCAL=0

FLASK_DEBUG=0
WHISPER_MODEL=base.en
```

Use the supplied `.env.example` as the source of truth for all supported settings and defaults. Provider and model availability can change over time.

**Important:** Never commit `.env` or publish API keys. The repository's `.gitignore` is configured to exclude `.env`.

### 5. Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

The main page provides navigation to the available modules.

| Module | URL |
|---|---|
| Video Resume Coach | `http://127.0.0.1:5000/` |
| Group Discussion Simulator | `http://127.0.0.1:5000/gd/` |
| Mock Interview | `http://127.0.0.1:5000/mock-interview/` |

Camera and microphone access should be tested on `localhost` or an HTTPS deployment.

---

## AI Provider Configuration

SPARK supports multiple AI providers. Configure only the services you want to use.

| Provider / service | Configuration |
|---|---|
| OpenAI | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| Google Gemini | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Groq | `GROQ_API_KEY`, `GROQ_MODEL` |
| NVIDIA | `NVIDIA_API_KEY`, `NVIDIA_MODEL` |
| OpenRouter | `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` |
| LM Studio | `LM_STUDIO_URL`, `LM_STUDIO_MODEL`, optional `LM_API_TOKEN` |
| Ollama | `OLLAMA_URL` and the relevant local model configuration |

### LM Studio

1. Install and open LM Studio.
2. Download a compatible chat model.
3. Start the local server from the Developer/Server section.
4. Confirm that the server is listening at the configured URL, normally `http://localhost:1234/v1`.
5. Optionally set `LM_STUDIO_MODEL` to the model identifier shown by LM Studio.
6. Set `PREFER_LOCAL=1` when the relevant provider-routing flow should try local services before cloud providers.

The Mock Interview module uses LM Studio for local question generation and evaluation when a model is available. Otherwise it uses guided questions and the basic scoring rubric. A context length of at least 8192 is recommended for video resume feedback. Use `python check_lmstudio.py` to help diagnose local connectivity.

### Ollama

Install Ollama, download a model and start its local service. The Group Discussion provider routing can use installed Ollama models when configured and available.

For example:

```bash
ollama pull llama3.2
```

Check the model name and local service URL against your Ollama installation.

### Provider and fallback behaviour

Provider selection and fallback order differ by module:

| Feature | AI / fallback |
|---|---|
| Group discussion | Configured cloud providers, LM Studio, Ollama, then labelled scripted demo responses |
| Video resume feedback | OpenAI, LM Studio, then basic rubric |
| Video transcription | Local Faster-Whisper, optional OpenAI Whisper, or manual transcript |
| Mock interview | LM Studio, then guided questions and rubric |

Setting `PREFER_LOCAL=1` prioritises local services in the Video Resume and Group Discussion routing. To prevent cloud AI fallback, leave cloud API keys unset.

Do not assume that configuring a provider for one module automatically makes every feature in all modules use that provider.

---

## Optional Offline Components

The project includes `setup_offline.py` to download assets used by the offline/browser-independent coaching and speech features.

Run it from the project root:

```bash
python setup_offline.py
```

Run this once while connected to the internet. It downloads the required MediaPipe assets, Whisper model and Kokoro voice files into `vendor/`.

You can choose a Faster-Whisper model using `WHISPER_MODEL` in `.env`, for example:

```env
WHISPER_MODEL=base.en
```

Available model choices depend on Faster-Whisper/CTranslate2 support and your hardware. Smaller models generally use fewer resources; larger models may take longer and require more memory.

FFmpeg is still required by the Video Resume Coach for video probing and audio extraction. Kokoro support is configured for Python versions below 3.14. The downloaded `vendor/` assets are not included in the Git repository.

With the required assets installed and a local LLM running, core practice features can run without cloud AI API requests. Browser speech and CDN fallbacks, external fonts, and cloud providers may still require connectivity.

### Practice without API keys

- **Video Resume:** use local Whisper or a manual transcript, then LM Studio or the basic rubric.
- **Group Discussion:** use a locally hosted model or clearly labelled demo dialogue.
- **Mock Interview:** use LM Studio or guided questions with a practice rubric.

---

## Docker Setup

Docker is an alternative to running the application directly in a Python virtual environment.

Requirements:
- Docker Desktop or Docker Engine.
- Docker Compose.
- Internet access during the image build to install dependencies and download the configured offline assets.

Build and start:

```bash
docker compose up -d --build
```

Open:

```text
http://localhost:5000
```

View logs:

```bash
docker compose logs -f web
```

Stop the application:

```bash
docker compose down
```

The Compose configuration maps the application to port `5000`, mounts selected project directories for development, and configures the container to reach host-based LM Studio and Ollama services through `host.docker.internal`.

The container runs with Flask debug mode disabled. If you change the Python dependencies or offline model configuration, rebuild the image.

---

## Tests

The repository includes routing and Group Discussion session/report tests.

Run the tests from the project root:

```bash
python -m unittest discover -s tests -v
```

For a running Docker container:

```bash
docker compose exec web python -m unittest discover -s tests -v
```

These tests do not replace end-to-end checks of camera permissions, microphone input, live model APIs, audio playback or a production Docker deployment.

---

## Data Handling and Limitations

- Group Discussion sessions are stored in server memory and are lost when the server restarts.
- Mock Interview sessions are also maintained in memory.
- The Mock Interview source document is parsed in memory; the route implementation does not persist the uploaded resume/job-description document.
- The Video Resume Coach uses a temporary upload workflow; its uploaded video is removed after processing in the current implementation.
- Optional cloud AI providers may receive prompts, transcripts or other data needed for the requested feature. Review the provider's data policies and obtain user consent before sending personal information.
- Browser speech recognition may rely on an external browser speech service. It is not necessarily offline.
- The local transcript rubric and mock-interview scoring are practice tools, not scientifically validated measures of candidate suitability.
- Webcam attention cues are not proof of cheating and must not be treated as such.
- Browser-based MediaPipe coaching may require internet access unless the offline assets have been downloaded and configured successfully.
- Offline voice and transcription features require their optional model assets and compatible dependencies.

### Before production deployment

This repository is a project/demo application. A production deployment should add or review:

- User authentication and access control.
- CSRF protection and secure session management.
- A generated, private `FLASK_SECRET_KEY`.
- HTTPS, rate limiting and upload restrictions.
- Persistent storage only where required, with retention and deletion controls.
- Privacy notices and consent for camera, microphone and third-party AI processing.
- Production-grade hosting rather than Flask's development server.
- Monitoring, error handling and broader integration tests.

---

## Contributing

Feedback and suggestions are welcome. For code contributions, coordinate with the project maintainers before making changes.

1. Work from an authorised checkout or fork.
2. Create a feature branch.
3. Make and test your changes.
4. Commit with a descriptive message.
5. Open a Pull Request describing the changes.

Example:

```bash
git checkout -b feature/your-feature
git add .
git commit -m "Add your feature"
git push -u origin feature/your-feature
```

---

**SPARK | Smart Placement Assessment & Recruitment Kit**
