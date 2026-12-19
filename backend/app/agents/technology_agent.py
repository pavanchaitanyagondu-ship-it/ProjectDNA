"""Technology Recommendation Agent (basic, Mid Review 1).
LLM+RAG when configured; otherwise transparent rule-based suggestions from
project keywords. Justifications never invent research evidence."""
from app.agents.common import rag_context, keywords
from app.services.llm_service import generate_json, LLMUnavailable

_RULES = [
    (["image", "leaf", "vision", "detection", "classification", "cnn"],
     [("Machine learning model", "Convolutional Neural Network (e.g. MobileNet/EfficientNet family)",
       "Image classification backbone; lightweight variants suit low-cost/mobile deployment."),
      ("Framework", "TensorFlow Lite / ONNX Runtime",
       "On-device inference for low-cost mobile deployment (evaluate on target hardware)."),
      ("Potential dataset", "PlantVillage (public plant-leaf dataset)",
       "Commonly used public dataset for leaf-disease classification; verify licence and class coverage.")]),
    (["text", "language", "chatbot", "nlp", "document", "sentiment"],
     [("Machine learning model", "Transformer-based language model via local Ollama",
       "Strong text understanding running locally, no API keys or cloud costs."),
      ("Framework", "FastAPI + LangChain/LangGraph",
       "API layer and agent orchestration for LLM applications.")]),
    (["recommendation", "recommend", "personalized"],
     [("Algorithm", "Collaborative filtering + content-based hybrid",
       "Standard baseline combination for recommender systems; evaluate offline first.")]),
    (["sensor", "iot", "time series", "forecast", "prediction"],
     [("Algorithm", "Gradient boosting / LSTM baseline comparison",
       "Compare classical and sequence models on held-out time-based splits.")]),
    (["web", "dashboard", "platform", "portal", "application"],
     [("Application technology", "React + Vite frontend, FastAPI backend",
       "Free, widely supported stack suitable for an academic prototype."),
      ("Database", "SQLite (prototype) / PostgreSQL (scale-up)",
       "SQLite needs no server; migrate only if concurrency demands it.")]),
]

_BASE = [
    ("Programming language", "Python 3.11", "Primary language for ML prototyping and FastAPI backend."),
    ("Framework", "FastAPI", "Typed, documented REST APIs with minimal overhead."),
    ("Database", "SQLite", "Portable, serverless storage for prototype-scale data."),
]


def _rule_based(state):
    text = f"{state['title']} {state['description']} {state.get('domain','')}".lower()
    recs, seen = [], set()
    for triggers, items in _RULES:
        if any(t in text for t in triggers):
            for cat, name, why in items:
                if name not in seen:
                    seen.add(name)
                    recs.append({"category": cat, "name": name,
                                 "purpose": why, "justification": "Rule-based match on project keywords (no LLM configured)."})
    for cat, name, why in _BASE:
        if name not in seen:
            recs.append({"category": cat, "name": name, "purpose": why,
                         "justification": "Default free/open-source prototype stack."})
    pref = (state.get("preferred_technologies") or "").strip()
    if pref:
        recs.append({"category": "User preference", "name": pref,
                     "purpose": "Preferred technology stated by the user.",
                     "justification": "Included per user constraint; validate compatibility during design."})
    return recs


def run_technology(state):
    papers = state.get("papers", [])
    try:
        out = generate_json(
            "Recommend implementation technologies for this student project. Categories: "
            "Programming language, Algorithm, Machine learning model, Framework, Database, "
            "Application technology, Potential dataset. Respect constraints. Use retrieved "
            "evidence only where it genuinely supports a choice; do not invent evidence.\n"
            f"Project: {state['title']} — {state['description']}\n"
            f"Domain: {state.get('domain','')}\nPreferred: {state.get('preferred_technologies','')}\n"
            f"Constraints: {state.get('constraints','')}\n\nEvidence:\n"
            + (rag_context(papers, limit=5, chars=500) if papers else "No papers retrieved.")
            + '\nReturn JSON array of {category, name, purpose, justification}.')
        recs = [{"category": str(r.get("category", "Framework")),
                 "name": str(r.get("name", "")), "purpose": str(r.get("purpose", "")),
                 "justification": str(r.get("justification", ""))}
                for r in (out if isinstance(out, list) else []) if r.get("name")]
        if recs:
            return {"recommendations": recs[:10],
                    "recommendation_note": "LLM recommendations grounded in project description and retrieved evidence."}
    except Exception:  # noqa: BLE001
        pass
    return {"recommendations": _rule_based(state),
            "recommendation_note": "Rule-based recommendations (LLM unavailable); validate against literature."}
