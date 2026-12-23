"""Adaptive mock-interview API. Sessions are intentionally in-memory and private."""
import json
import re
import time
import uuid
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from flask import Blueprint, jsonify, render_template, request

from providers import lmstudio_provider as lmstudio
from providers import local_tts, local_whisper

mock_bp = Blueprint("mock", __name__, url_prefix="/mock-interview")
_sessions = {}
MAX_SOURCE_CHARS = 14000


def clean(value, limit):
    return " ".join(str(value or "").split())[:limit]


def extract_upload(upload):
    """Extract text locally; no uploaded resume is persisted."""
    name = upload.filename or ""
    ext = Path(name).suffix.lower()
    raw = upload.read()
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError("Please use a file smaller than 5 MB.")
    if ext in {".txt", ".md"}:
        return raw.decode("utf-8", errors="replace")
    if ext == ".docx":
        with zipfile.ZipFile(__import__("io").BytesIO(raw)) as doc:
            root = ElementTree.fromstring(doc.read("word/document.xml"))
        return " ".join(node.text or "" for node in root.iter() if node.tag.endswith("}t"))
    if ext == ".pdf":
        try:
            from pypdf import PdfReader
            return " ".join(page.extract_text() or "" for page in PdfReader(__import__("io").BytesIO(raw)).pages)
        except ImportError:
            raise ValueError("PDF reading needs pypdf. Install requirements or paste the text instead.")
        except Exception:
            raise ValueError("We could not read this PDF. Please paste its text instead.")
    raise ValueError("Use a PDF, DOCX, TXT or Markdown file.")


def fallback_question(session, number):
    role = session["role"] or "the role"
    level = session["experience"]
    bank = {
        "Fresher": [
            f"Tell me about yourself and what makes you interested in {role}.",
            "Walk me through a project you are proud of. What did you personally contribute?",
            "Describe a time you had to learn something quickly. How did you approach it?",
            "How would you prioritise tasks if two deadlines arrived at the same time?",
        ],
        "1–3 years": [
            f"What experience has prepared you best for {role}?",
            "Tell me about a difficult problem you owned from diagnosis to outcome.",
            "Describe feedback that changed how you work.",
            "How do you communicate risk or a delay to stakeholders?",
        ],
        "4+ years": [
            f"What is the highest-impact work you have led that relates to {role}?",
            "Tell me about a decision you made with incomplete information.",
            "How do you develop people while still delivering on a demanding deadline?",
            "Describe a disagreement with a peer or stakeholder and how you resolved it.",
        ],
    }
    return bank.get(level, bank["Fresher"])[(number - 1) % 4]


def ask_local(session, instruction, default):
    model = lmstudio.pick_model()
    if not model:
        return default, "Guided local rubric"
    system = "You are a fair mock interviewer. Never accuse a candidate of cheating. Be concise and return valid JSON only."
    prompt = f"""Context: {session['source'][:6000] or 'No document supplied'}
Role: {session['role'] or 'not specified'}; experience: {session['experience']}; difficulty: {session['difficulty']}.
{instruction}
Return {{\"question\": \"one interview question\"}}."""
    try:
        raw = lmstudio.chat(model, system, prompt, temperature=0.55, max_tokens=350)
        data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        question = clean(data.get("question"), 700)
        return (question or default), f"Local model: {model}"
    except Exception:
        return default, "Guided local rubric (model unavailable)"


def score_session(session):
    answers = session["answers"]
    words = sum(len(re.findall(r"\w+", item["answer"])) for item in answers)
    answered = len(answers)
    per_answer = []
    for item in answers:
        text = item["answer"].lower()
        wc = len(re.findall(r"\w+", text))
        has_action = any(x in text for x in ("i built", "i led", "i created", "i decided", "i implemented", "i analysed", "i analyzed", "i worked"))
        has_outcome = any(x in text for x in ("result", "increased", "reduced", "improved", "learned", "delivered", "%", "saved"))
        has_example = any(x in text for x in ("for example", "for instance", "during", "when i", "in my project"))
        per_answer.append({"question": item["question"], "words": wc, "action": has_action, "outcome": has_outcome, "example": has_example})
    depth = min(25, int(sum(min(1, x["words"] / 65) * 8 + x["action"] * 3 + x["outcome"] * 3 for x in per_answer)))
    coverage = min(30, answered * 7)
    clarity = min(25, 8 + sum(1 for a in answers if len(a["answer"]) > 180) * 6)
    preparation = 12 if session["source"] else 8
    score = max(1, min(100, coverage + depth + clarity + preparation))
    attention = session.get("attention", {})
    all_text = " ".join(a["answer"] for a in answers).lower()
    markers = {
        "Situation": any(x in all_text for x in ("when i", "during", "at my", "in my project", "the situation")),
        "Action": any(x in all_text for x in ("i built", "i led", "i created", "i decided", "i implemented", "i analyzed", "i worked")),
        "Outcome": any(x in all_text for x in ("result", "increased", "reduced", "improved", "learned", "so that", "%")),
        "Reflection": any(x in all_text for x in ("next time", "i would", "i learned", "looking back")),
    }
    strengths = []
    improvements = []
    for item in per_answer:
        q = item["question"][:86]
        if item["outcome"]:
            strengths.append(f"You connected an answer to an outcome when discussing “{q}”.")
        elif item["action"]:
            strengths.append(f"You made your own contribution clear in response to “{q}”.")
        elif item["words"] >= 55:
            strengths.append(f"You developed a complete response to “{q}”.")
        if item["words"] < 28:
            improvements.append(f"For “{q}”, add context, the action you took, and the result.")
        elif not item["example"]:
            improvements.append(f"Anchor “{q}” in one specific real example instead of speaking generally.")
        elif not item["outcome"]:
            improvements.append(f"Finish “{q}” with a measurable result or what you learned.")
    if markers["Action"]:
        strengths.append("You described actions you personally took, which makes your examples easier to assess.")
    if markers["Outcome"]:
        strengths.append("You included outcomes or learning in at least one answer.")
    for label, present in markers.items():
        if not present:
            improvements.append(f"Add the {label.lower()} to one answer so your examples have a clearer story.")
    if not strengths:
        strengths.append("You completed the interview and now have a set of answers to build on.")
    if not improvements:
        improvements.append("Choose your strongest answer and make its outcome more concrete with a result or lesson.")
    return {
        "score": score,
        "breakdown": [
            {"name": "Answer coverage", "score": coverage, "max": 30},
            {"name": "Depth & examples", "score": depth, "max": 25},
            {"name": "Clarity & structure", "score": clarity, "max": 25},
            {"name": "Role preparation", "score": preparation, "max": 20},
        ],
        "strengths": list(dict.fromkeys(strengths))[:4],
        "improvements": list(dict.fromkeys(improvements))[:4],
        "answer_reviews": per_answer,
        "attention_note": ("Camera coaching recorded %s sustained off-camera episodes. This is a practice cue, not evidence of cheating."
                           % attention.get("sustained_episodes", 0)),
        "think_seconds": round(session.get("think_seconds", 0)),
        "mode": session.get("mode", "Guided local rubric"),
    }


def llm_score_session(session, fallback):
    """Use the same local-model-first principle as Video Resume; fallback stays explicit."""
    model = lmstudio.pick_model()
    if not model:
        return fallback
    transcript = "\n\n".join(
        f"Q{i + 1}: {item['question']}\nA{i + 1}: {item['answer']}"
        for i, item in enumerate(session["answers"])
    )
    prompt = f"""Evaluate this mock interview using ONLY the answers below. Do not invent experience.
Role: {session['role'] or 'Not specified'}
Experience level: {session['experience']}
Candidate context: {session['source'][:5000]}

{transcript[:14000]}

Return only JSON with: score (0-100 integer), summary (2 sentences), strengths (3 concrete strings), improvements (3 concrete strings), breakdown (array of exactly four objects with name, score, max; use Answer coverage/30, Depth & examples/25, Clarity & structure/25, Role preparation/20). Refer to a specific answer or detail in every strength and improvement. Do not mention eye contact or cheating."""
    try:
        raw = lmstudio.chat(model, "You are a rigorous, constructive interview evaluator. Be evidence-based and return valid JSON only.", prompt, temperature=0.25, max_tokens=1200)
        data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        breakdown = data.get("breakdown")
        if not isinstance(breakdown, list) or len(breakdown) != 4:
            raise ValueError("invalid breakdown")
        fallback.update({
            "score": max(0, min(100, int(data["score"]))),
            "summary": clean(data.get("summary"), 700),
            "strengths": [clean(x, 350) for x in data.get("strengths", []) if isinstance(x, str)][:4] or fallback["strengths"],
            "improvements": [clean(x, 350) for x in data.get("improvements", []) if isinstance(x, str)][:4] or fallback["improvements"],
            "breakdown": [{"name": clean(x.get("name"), 60), "score": max(0, int(x.get("score", 0))), "max": max(1, int(x.get("max", 20)))} for x in breakdown],
            "mode": f"Local model evaluation: {model}",
        })
    except Exception as exc:
        print(f"Mock interview local evaluation failed: {type(exc).__name__}: {exc}")
    return fallback


@mock_bp.get("/")
def index():
    return render_template("mock_interview.html", local_tts=local_tts.available(), local_stt=local_whisper.available())


@mock_bp.post("/start")
def start():
    source = clean(request.form.get("source_text"), MAX_SOURCE_CHARS)
    upload = request.files.get("source_file")
    if upload and upload.filename:
        try:
            source = clean(extract_upload(upload), MAX_SOURCE_CHARS)
        except ValueError as exc:
            return jsonify(ok=False, message=str(exc)), 400
    if not source:
        return jsonify(ok=False, message="Upload a resume/job description or paste its text."), 400
    session = {
        "id": uuid.uuid4().hex, "source": source, "source_kind": request.form.get("source_kind", "resume"),
        "role": clean(request.form.get("role"), 120), "experience": request.form.get("experience", "Fresher"),
        "difficulty": request.form.get("difficulty", "Balanced"), "answers": [], "think_started": None,
        "think_seconds": 0, "attention": {}, "created": time.time(),
    }
    question, mode = ask_local(session, "Ask the first question tailored to this candidate.", fallback_question(session, 1))
    session["mode"] = mode
    session["question"] = question
    _sessions[session["id"]] = session
    return jsonify(ok=True, session_id=session["id"], question=question, mode=mode, question_number=1)


@mock_bp.post("/answer")
def answer():
    data = request.get_json(silent=True) or {}
    session = _sessions.get(data.get("session_id"))
    if not session:
        return jsonify(ok=False, message="This practice session has expired. Start a new one."), 404
    answer_text = clean(data.get("answer"), 5000)
    if len(answer_text) < 2:
        return jsonify(ok=False, message="Add an answer before continuing."), 400
    if session["think_started"]:
        session["think_seconds"] += time.time() - session["think_started"]
        session["think_started"] = None
    session["answers"].append({"question": session["question"], "answer": answer_text})
    n = len(session["answers"])
    follow_up = len(answer_text.split()) < 28 or (n % 3 == 1 and n < 6)
    if follow_up:
        default = "Could you make that more specific? What was your action and what changed as a result?"
        instruction = f"Ask one constructive follow-up based on this answer: {answer_text[:2500]}"
    else:
        default = fallback_question(session, n + 1)
        instruction = f"Ask the next interview question after this answer: {answer_text[:2500]}"
    question, mode = ask_local(session, instruction, default)
    session["question"], session["mode"] = question, mode
    return jsonify(ok=True, question=question, is_follow_up=follow_up, question_number=n + 1, mode=mode)


@mock_bp.post("/think")
def think():
    data = request.get_json(silent=True) or {}
    session = _sessions.get(data.get("session_id"))
    if not session:
        return jsonify(ok=False, message="Session expired."), 404
    active = bool(data.get("active"))
    if active and not session["think_started"]:
        session["think_started"] = time.time()
    elif not active and session["think_started"]:
        session["think_seconds"] += time.time() - session["think_started"]
        session["think_started"] = None
    return jsonify(ok=True)


@mock_bp.post("/finish")
def finish():
    data = request.get_json(silent=True) or {}
    session = _sessions.get(data.get("session_id"))
    if not session or not session["answers"]:
        return jsonify(ok=False, message="Answer at least one question before requesting feedback."), 400
    session["attention"] = data.get("attention") if isinstance(data.get("attention"), dict) else {}
    return jsonify(ok=True, report=llm_score_session(session, score_session(session)))


@mock_bp.post("/transcribe")
def transcribe():
    audio = request.files.get("audio")
    if not audio:
        return jsonify(ok=False, message="No audio received."), 400
    if not local_whisper.available():
        return jsonify(ok=False, message="Offline speech recognition is not installed. Run setup_offline.py."), 503
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "answer.webm"
        audio.save(path)
        try:
            text = local_whisper.transcribe(path)
        except Exception:
            return jsonify(ok=False, message="Could not transcribe this recording. Try again or type your answer."), 500
    return jsonify(ok=True, text=text)


@mock_bp.post("/tts")
def tts():
    data = request.get_json(silent=True) or {}
    text = clean(data.get("text"), 600)
    if not text:
        return jsonify(ok=False, message="No question to speak."), 400
    if not local_tts.available():
        return jsonify(ok=False, message="Offline voice is not installed."), 503
    try:
        from flask import Response
        return Response(local_tts.synthesize(text, "af_heart", 1.0), mimetype="audio/wav")
    except Exception:
        return jsonify(ok=False, message="Could not generate interviewer audio."), 500
