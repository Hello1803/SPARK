"""GD simulator routes.

    GET  /gd/        the page
    POST /gd/start   create a session -> agents, models, first moderator line
    POST /gd/step    generate the next AI turn (the browser calls this repeatedly)
    POST /gd/speak   the student's turn (empty text = pass)
"""
import random

from flask import Blueprint, jsonify, render_template, request

from . import llm
from .personas import PERSONAS
from .session import store
from .topics import TOPICS

gd_bp = Blueprint("gd", __name__, url_prefix="/gd")

# join: number of rounds where the student speaks; watch: number of agent turns
LENGTHS = {
    "join": {"short": 3, "medium": 5, "long": 7},
    "watch": {"short": 6, "medium": 10, "long": 14},
}
MAX_STUDENT_CHARS = 1200


def _clean_text(value, limit):
    return " ".join(str(value or "").split())[:limit]


def _error(message, status=400):
    return jsonify({"ok": False, "message": message}), status


def _session_or_404(data):
    return store.get(str(data.get("session_id", "")))


@gd_bp.route("/", methods=["GET"])
def index():
    provider = llm.active_provider()
    lineup = []
    preview = [dict(p) for p in PERSONAS]
    llm.assign(preview)
    for p in preview:
        _, model = llm.resolve(p)
        missing = provider == "ollama" and model not in (p["model"], f"{p['model']}:latest")
        lineup.append(dict(p, using=f"{_}: {model}" if model else None, missing=missing))
    return render_template("gd.html", topics=TOPICS, lineup=lineup, provider=provider,
                           why_demo=llm.why_demo() if provider == "demo" else "")


@gd_bp.route("/start", methods=["POST"])
def start():
    data = request.get_json(silent=True) or {}
    mode = data.get("mode") if data.get("mode") in ("join", "watch") else "join"
    topic = _clean_text(data.get("topic"), 200) or random.choice(TOPICS)
    rounds = LENGTHS[mode].get(data.get("length"), LENGTHS[mode]["medium"])
    name = _clean_text(data.get("student_name"), 40)
    if mode == "join" and not name:
        return _error("Enter your name so the participants can address you.")

    count = data.get("participant_count", 4)
    personalities = data.get("personalities", [])
    if type(count) is not int or not 2 <= count <= 8:
        return _error("Choose between 2 and 8 AI participants.")
    if not isinstance(personalities, list) or len(personalities) > count or any(not isinstance(x, str) or len(x) > 400 for x in personalities):
        return _error("Invalid custom personalities (maximum 400 characters each).")
    session = store.create(topic=topic, mode=mode, rounds=rounds, student_name=name or "You", participant_count=count, custom_personalities=personalities)
    first = session.start()
    return jsonify({
        "ok": True,
        "session_id": session.id,
        "topic": topic,
        "mode": mode,
        "student_name": session.student_name,
        "agents": session.public_agents(),
        "turns": first,
        "total_turns": session.total_turns(),
        **session.status(),
    })


@gd_bp.route("/step", methods=["POST"])
def step():
    session = _session_or_404(request.get_json(silent=True) or {})
    if not session:
        return _error("This discussion has expired. Please start a new one.", 404)
    if not session.lock.acquire(blocking=False):
        return jsonify({"ok": True, "busy": True, "turns": [], **session.status()})
    try:
        new_turns = session.step()
    finally:
        session.lock.release()
    return jsonify({"ok": True, "turns": new_turns, **session.status()})


@gd_bp.route("/speak", methods=["POST"])
def speak():
    data = request.get_json(silent=True) or {}
    session = _session_or_404(data)
    if not session:
        return _error("This discussion has expired. Please start a new one.", 404)
    text = _clean_text(data.get("text"), MAX_STUDENT_CHARS)
    with session.lock:
        try:
            new_turns = session.student_turn(text)
        except ValueError as exc:
            return _error(str(exc), 409)
    return jsonify({"ok": True, "turns": new_turns, **session.status()})
