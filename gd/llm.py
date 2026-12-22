"""Cloud-first GD routing; each character keeps its assigned provider until failure."""
import json, os, time, urllib.request
from config.provider_config import ProviderConfig
from providers.provider_factory import ProviderFactory
OLLAMA_URL = os.getenv("OLLAMA_URL", os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
_installed_cache = {"at": 0.0, "models": []}


def installed_ollama_models():
    """Models installed in Ollama, or [] if Ollama isn't running. Cached for 20 s."""
    if time.time() - _installed_cache["at"] < 20:
        return _installed_cache["models"]
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=2) as resp:
            models = [m["name"] for m in json.load(resp).get("models", [])]
    except Exception:
        models = []
    _installed_cache.update(at=time.time(), models=models)
    return models



def cloud_providers():
    return ProviderConfig().get_available_providers()

def active_provider():
    if cloud_providers(): return "cloud-first"
    return "ollama" if installed_ollama_models() else "demo"

def assign(agents):
    providers = cloud_providers()
    for i, agent in enumerate(agents):
        agent["provider"] = providers[i % len(providers)] if providers else "ollama"

def candidates(agent, failed=()):
    config = ProviderConfig()
    cloud = cloud_providers()
    preferred = agent.get("provider")
    ordered = ([preferred] if preferred in cloud else []) + [x for x in cloud if x != preferred]
    for provider in ordered:
        if provider not in failed:
            yield provider, config.get_provider_config(provider)["model"]
    models = installed_ollama_models()
    if models and "ollama" not in failed:
        wanted = os.getenv("OLLAMA_MODEL") or agent.get("model")
        yield "ollama", next((m for m in models if m in (wanted, f"{wanted}:latest")), models[0])

def resolve(agent):
    return next(candidates(agent), ("demo", None))

def why_demo():
    return "No configured cloud API or reachable installed Ollama model. Demo lines are not AI responses."

def chat(provider, model, system, user):
    if provider == "ollama":
        from openai import OpenAI
        client = OpenAI(api_key="ollama", base_url=f"{OLLAMA_URL}/v1", timeout=120, max_retries=0)
        result = client.chat.completions.create(model=model, messages=[{"role":"system","content":system},{"role":"user","content":user}], temperature=0.85, max_tokens=250)
        return result.choices[0].message.content or ""
    return ProviderFactory().create_provider(provider).generate_response(system, [{"role":"user","content":user}], model=model, temperature=0.7, max_tokens=300)
