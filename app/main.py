import os
import json
import re
from datetime import datetime
from typing import Dict, Optional
from langgraph.graph import StateGraph, END
try:
    from langchain.prompts import PromptTemplate
except Exception:
    try:
        from langchain import PromptTemplate
    except Exception:
        PromptTemplate = None
from .pdf_writer import write_pdf
from .email_sender import send_email
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# Import langsmith if available (optional instrumentation)
try:
    import langsmith
    LANGSMITH_AVAILABLE = True
except Exception:
    langsmith = None
    LANGSMITH_AVAILABLE = False
# (write_pdf and send_email already imported above)

def validate_input(state: Dict) -> Dict:
    q = state.get("question", "").strip()
    e = state.get("email", "").strip()
    if not q or not e:
        return {"answer": "Ingrese pregunta y correo válidos."}
    return {}

def classify_question(state: Dict) -> Dict:
    q = state.get("question", "")
    if re.search(r"\b(código|programación|software|python|java|javascript|tecnología)\b", q, re.I):
        return {"category": "tecnología"}
    if re.search(r"\b(matemátic|álgebra|geometría|derivad|integral|probabilidad)\b", q, re.I):
        return {"category": "matemática"}
    if re.search(r"\b(salud|medicina|biología|nutrición)\b", q, re.I):
        return {"category": "salud"}
    return {"category": "general"}

def retrieve_context(state: Dict) -> Dict:
    c = state.get("category", "general")
    if c == "tecnología":
        ctx = "Respuestas técnicas generales. No ejecuta código ni accede a servicios externos."
    elif c == "matemática":
        ctx = "Explicaciones matemáticas paso a paso sin notación avanzada."
    elif c == "salud":
        ctx = "Información general, no reemplaza consejo profesional."
    else:
        ctx = "Respuesta informativa y concisa."
    return {"context": ctx}

def generate_answer(state: Dict) -> Dict:
    q = state.get("question", "")
    c = state.get("category", "general")
    ctx = state.get("context", "")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        llm_text = call_llm(q, c, ctx, api_key)
        if llm_text:
            return {"answer": llm_text}
    # Construir plantilla base para la respuesta (independiente de si hay API key)
    if PromptTemplate is not None:
        tmpl = PromptTemplate.from_template(
            "Categoría: {category}\nContexto: {context}\nPregunta: {question}\nRespuesta: "
            "A continuación se presenta una respuesta clara y útil basada en la categoría y el contexto. "
            "La respuesta no usa servicios externos ni ejecuta código."
        )
        base = tmpl.format(category=c, context=ctx, question=q)
    else:
        base = f"Categoría: {c}\nContexto: {ctx}\nPregunta: {q}\nRespuesta: "
    text = base + "\n" + build_response_text(q, c, ctx)
    return {"answer": text}

def build_response_text(question: str, category: str, context: str) -> str:
    if category == "matemática":
        return "Identificación del problema, planteamiento, desarrollo y conclusión resumida."
    if category == "tecnología":
        return "Descripción conceptual, buenas prácticas y pasos generales aplicables."
    if category == "salud":
        return "Información general y recomendaciones de estilo de vida."
    return "Explicación breve y directa con puntos clave."

def call_llm(question: str, category: str, context: str, api_key: str) -> Optional[str]:
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    url = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Eres un asistente que responde de forma clara, fiel y útil."},
            {"role": "user", "content": f"Categoría: {category}\nContexto: {context}\nPregunta: {question}\nResponde con una explicación concreta y aplicable."}
        ],
        "temperature": 0.2,
    }
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    try:
        req = Request(url, data=data, headers=headers, method="POST")
        with urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        choices = body.get("choices", [])
        if choices:
            msg = choices[0].get("message", {})
            return msg.get("content") or ""
    except (URLError, HTTPError, TimeoutError, ValueError):
        return None
    return None
def persist_and_email(state: Dict) -> Dict:
    ans = state.get("answer", "")
    q = state.get("question", "")
    email = state.get("email", "")
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = os.path.join(os.getcwd(), "storage", "answers")
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, f"respuesta-{ts}.pdf")
    write_pdf(f"Pregunta:\n{q}\n\nRespuesta:\n{ans}", pdf_path)
    status = send_email(email, "Respuesta de la aplicación IA", ans, [pdf_path])
    return {"pdf_path": pdf_path, "email_status": status}

def build_graph():
    g = StateGraph(dict)
    g.add_node("validar", validate_input)
    g.add_node("clasificar", classify_question)
    g.add_node("contexto", retrieve_context)
    g.add_node("responder", generate_answer)
    g.add_node("persistir_enviar", persist_and_email)
    g.add_edge("validar", "clasificar")
    g.add_edge("clasificar", "contexto")
    g.add_edge("contexto", "responder")
    g.add_edge("responder", "persistir_enviar")
    g.add_edge("persistir_enviar", END)
    g.set_entry_point("validar")
    return g.compile()

def run_pipeline(question: str, email: str) -> Dict:
    app = build_graph()
    state = {"question": question, "email": email}
    out = app.invoke(state)
    return {**state, **out}
