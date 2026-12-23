# SPARK
### Smart Placement Assessment & Recruitment Kit

SPARK is a web-based interview preparation and assessment application built with Flask. It brings together three practice modules: a Video Resume Coach, an AI-powered Group Discussion Simulator, and an Adaptive Mock Interview.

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
- Speech transcription using local Whisper when configured, or the OpenAI transcription API when available.
- Interview-introduction feedback with a score, strengths, improvement suggestions and a suggested script.
- A basic transcript-based rubric when an AI feedback provider is unavailable.

The feedback evaluates the transcript. It does not claim to assess a candidate's actual speaking quality, accent, facial expression or body language.

### 2. Group Discussion Simulator

Practise a structured group discussion with AI participants, either by joining the discussion or observing it.

**Features**
- Join mode and watch-only mode.
- Built-in discussion topics.
- Four default AI personas: Rohan, Priya, Arjun and Meera.
- Advanced setup for 2–8 AI participants and optional custom personality prompts.
- Opening statements, discussion rounds and a conclusion.
- Student turns, pass option and participant responses.
- Optional browser speech input and text-to-speech.
- Optional offline speech-to-text with Faster-Whisper and offline voice generation with Kokoro.
- A participation report after a completed discussion that the student joined.

AI participants can use configured cloud providers or supported local model services. If no model service is available, the simulator can use clearly identified demo dialogue.

### 3. Adaptive Mock Interview

Practise an interview using a resume, job description or manually supplied context.

**Features**
- Accepts PDF, DOCX, TXT and Markdown source documents, or pasted text.
- Role, experience-level and difficulty configuration.
- Questions generated using a local model through LM Studio when available.
- Follow-up questions based on the candidate's previous answers.
- A thinking-time control.
- Browser webcam coaching using MediaPipe Face Landmarker.
- Final practice report with an overall score, score breakdown, strengths, improvement areas and per-answer review.

The webcam feature records aggregate sustained-look-away cues for practice feedback. It does **not** identify cheating or establish that a candidate has behaved dishonestly. The interview scoring is an explainable practice rubric, not a validated recruitment assessment.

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
| Deployment | Docker, Docker Compose |

---

## Project Structure

```text
SPARK_Mock_Interview/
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
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Getting Started

### Requirements

- Python 3.10 or later.
- pip.
- A modern browser such as Chrome or Edge.
- FFmpeg available on `PATH` for video validation and audio extraction/transcription.
- Optional: API keys for cloud AI providers, or a locally running LM Studio/Ollama service.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

Replace the example repository URL with the actual GitHub URL. If the repository has a different directory name, enter that directory instead.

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

The Mock Interview module uses LM Studio for local question generation when a model is available. If it is unavailable, the module can fall back to its built-in question bank.

### Ollama

Install Ollama, download a model and start its local service. The Group Discussion provider routing can use installed Ollama models when configured and available.

For example:

```bash
ollama pull llama3.2
```

Check the model name and local service URL against your Ollama installation.

### Provider and fallback behaviour

Provider selection and fallback order differ by module. The Group Discussion simulator can distribute participants across configured providers and try alternatives when a provider fails. The Video Resume Coach has its own feedback/transcription fallback paths. The Mock Interview module uses its local-model question generation path and built-in questions when necessary.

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

FFmpeg is still required by the Video Resume Coach for video probing and audio extraction.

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

Contributions and improvements are welcome.

1. Fork the repository.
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

## License

No license is currently specified. Unless a license is added to this repository, the default copyright rules apply and reuse or redistribution is not automatically granted.

---

**SPARK | Smart Placement Assessment & Recruitment Kit**
