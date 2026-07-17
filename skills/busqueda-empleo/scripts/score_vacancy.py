"""
score_vacancy.py — scoring determinista para la skill busqueda-empleo.

Uso:
    from score_vacancy import score_vacancy
    result = score_vacancy(vacancy_dict)
    # result = {"score": int, "stars": int, "breakdown": {...}, "disqualified": str|None}

`vacancy_dict` esperado (todos los campos como string, usa "" si no aplica):
{
    "title": "...",
    "company": "...",
    "company_id": "...",         # opcional — ID de la empresa en el portal, si el actor lo da
    "location_text": "...",      # ciudad/estado tal como lo dio el portal
    "modality": "remoto|hibrido|presencial|",
    "salary_text": "...",        # texto crudo del salario, puede venir vacío
    "seniority_text": "...",     # texto crudo de años/nivel pedido
    "stack_text": "...",         # descripción completa / requisitos, para buscar keywords
    "portal": "...",
    "posted_date_iso": "YYYY-MM-DD",
}

Este script NO decide qué actor de Apify llamar ni cómo escribir en Notion —
solo el número. La skill (SKILL.md) es responsable de orquestar todo lo demás.
"""

import re
from datetime import date

MAX_DAYS_SINCE_POSTED = 7

ROLE_NOUNS = r"(developer|engineer|dev|desarrollador(?:a)?|programador(?:a)?|ingeniero(?:a)?)"
SENIORITY_WORDS = r"(senior|sr\.?|lead|staff|principal|architect|arquitecto(?:a)?)"

# Frases que SÍ indican que el puesto en sí es senior/lead (no un compañero de equipo)
SENIORITY_ROLE_PATTERNS = [
    re.compile(rf"\b{SENIORITY_WORDS}s?\s+{ROLE_NOUNS}\b", re.IGNORECASE),   # "Senior Developer", "Lead Engineer"
    re.compile(rf"\b{ROLE_NOUNS}\s+{SENIORITY_WORDS}s?\b", re.IGNORECASE),   # "Desarrollador Senior", "Ingeniero Lead"
    re.compile(rf"\b(buscamos|solicitamos|vacante|puesto|posici[oó]n|position|role)\s+(de\s+|para\s+)?(un[ao]?\s+)?{SENIORITY_WORDS}s?\b", re.IGNORECASE),
    re.compile(rf"\bnivel\s+{SENIORITY_WORDS}\b", re.IGNORECASE),
    re.compile(rf"^\s*{SENIORITY_WORDS}s?\b", re.IGNORECASE),                # el texto empieza directo con "Senior ..." / "Lead ..."
]

# Frases que indican que la palabra se refiere a un COMPAÑERO/colega, no al rol vacante —
# si esto matchea cerca de la palabra, NO se descalifica solo por eso.
COLLEAGUE_CONTEXT_PATTERNS = [
    re.compile(rf"\b(compa[ñn]er[oa]s?|equipo\s+de|junto\s+a|con\s+(un\s+)?otros?|apoy[oa]|mentor[ií]a|reportando\s+a|tu\s+lead)\b.{{0,25}}{SENIORITY_WORDS}", re.IGNORECASE),
    re.compile(rf"{SENIORITY_WORDS}.{{0,25}}\b(compa[ñn]er[oa]s?|del\s+equipo|te\s+apoyar[aá]|te\s+guiar[aá])\b", re.IGNORECASE),
]

BLOCKLIST_COMPANIES = {
    "bairesdev", "globant", "softtek", "tcs", "tata consultancy services",
    "cognizant", "wipro", "hcltech", "infosys", "tech mahindra", "luxoft",
    "encora", "wizeline", "capgemini", "softserve", "itransition", "motive",
    "ntt data", "ids", "ids global", "ids-global",
}

# IDs de empresa por portal, más confiables que el nombre (evita variaciones de
# escritura o subsidiarias). Formato: "portal:id", ej. "linkedin:1035" o
# "computrabajo:4821". Llénalo desde perfil-candidato.md conforme el usuario
# vaya identificando IDs de empresas a evitar en cada portal.
BLOCKLIST_COMPANY_IDS = set()

STRONG_STACK = ["java", "spring boot", "spring", "node.js", "node", "typescript"]
GOOD_STACK = ["react", "angular", "postgresql", "mysql", "mongodb", "rest", "git", "next.js"]

HYBRID_ONSITE_GOOD_LOCATIONS = [
    "nuevo león", "nuevo leon", "monterrey", "guadalajara", "jalisco",
    "tijuana", "baja california", "puebla", "yucatán", "yucatan", "mérida", "merida",
]
CDMX_LOCATIONS = ["cdmx", "ciudad de méxico", "ciudad de mexico", "estado de méxico",
                   "estado de mexico", "edomex", "edo. méx", "edo. mex"]

CDMX_SALARY_THRESHOLD_MXN = 55000
REMOTE_MIN_SALARY_MXN = 18000
TARGET_RANGE_MIN_MXN = 35000
TARGET_RANGE_MAX_MXN = 50000


def _extract_mxn_amount(text):
    """Extrae el número más grande tipo MXN mensual del texto de salario. Best-effort."""
    if not text:
        return None
    numbers = re.findall(r"[\d,]{4,}", text.replace(".", ","))
    amounts = []
    for n in numbers:
        try:
            amounts.append(int(n.replace(",", "")))
        except ValueError:
            continue
    return max(amounts) if amounts else None


def _is_blocked_company(company, portal=None, company_id=None):
    c = (company or "").lower()
    if any(re.search(rf"\b{re.escape(b)}\b", c) for b in BLOCKLIST_COMPANIES):
        return True
    if portal and company_id:
        if f"{portal}:{company_id}" in BLOCKLIST_COMPANY_IDS:
            return True
    return False


def _title_says_senior(title):
    """El TÍTULO del puesto es la señal más confiable — si ahí dice
    Senior/Lead/etc., casi siempre es el nivel real del puesto, no un colega.
    Aun así se descarta la excepción rara de "Team Lead" como beneficio
    (ej. "gana un viaje con tu Team Lead") con el mismo chequeo de contexto."""
    t = (title or "")
    if any(p.search(t) for p in COLLEAGUE_CONTEXT_PATTERNS):
        return False
    return bool(re.search(SENIORITY_WORDS, t, re.IGNORECASE))


def _body_says_senior_role(seniority_text, stack_text=""):
    """Revisa el cuerpo/descripción con patrones que exigen que la palabra
    esté pegada a un sustantivo de rol o a una frase de "buscamos/vacante de",
    para no descalificar por menciones de compañeros senior/lead."""
    combined = f"{seniority_text or ''} {stack_text or ''}"
    if any(p.search(combined) for p in COLLEAGUE_CONTEXT_PATTERNS):
        # hay mención de colega cerca de la palabra — no la cuentes como rol,
        # salvo que ADEMÁS haya un patrón fuerte de rol en otra parte del texto
        stripped = combined
        for p in COLLEAGUE_CONTEXT_PATTERNS:
            stripped = p.sub("", stripped)
        return any(p.search(stripped) for p in SENIORITY_ROLE_PATTERNS)
    return any(p.search(combined) for p in SENIORITY_ROLE_PATTERNS)


def _is_senior_disqualifying(title, seniority_text, stack_text=""):
    """Descalifica solo si el PUESTO en sí es Senior/Lead/Staff/Principal/
    Architect — nunca por mencionar compañeros senior o un lead como colega
    ("apóyate con compañeros seniors", "reportando a tu Lead")."""
    if _title_says_senior(title):
        return True
    if _body_says_senior_role(seniority_text, stack_text):
        return True
    combined = f"{title or ''} {seniority_text or ''}".lower()
    if re.search(r"\b(5|6|7|8|9|10)\+?\s*(años|years)", combined):
        return True
    return False


def _is_too_old(posted_date_iso, today=None):
    """Compara la fecha de publicación (formato YYYY-MM-DD) contra la fecha
    REAL del sistema — nunca contra la "sensación" del modelo de qué mes es.
    Devuelve (too_old: bool, days_elapsed: int|None, reason: str|None)."""
    if not posted_date_iso:
        return False, None, "sin fecha de publicación verificable — revisar manualmente"
    try:
        y, m, d = (int(p) for p in posted_date_iso.split("-"))
        posted = date(y, m, d)
    except Exception:
        return False, None, f"fecha '{posted_date_iso}' no se pudo parsear como YYYY-MM-DD"

    today = today or date.today()
    days_elapsed = (today - posted).days

    if days_elapsed < 0:
        return False, days_elapsed, "fecha de publicación en el futuro — revisar manualmente"
    if days_elapsed > MAX_DAYS_SINCE_POSTED:
        return True, days_elapsed, None
    return False, days_elapsed, None


def score_vacancy(v, today=None):
    """`today` debe venir de la fecha REAL del sistema (ej. `date +%F` en bash
    o `datetime.date.today()` corrido en ese mismo momento) — nunca la
    asumas ni la calcules de memoria en el modelo. Si no se pasa, el script
    usa `date.today()` de Python al momento de ejecutarse, lo cual también
    es confiable porque corre en el sandbox real."""
    title = v.get("title", "")
    company = v.get("company", "")
    company_id = v.get("company_id", "")
    portal = v.get("portal", "")
    seniority_text = v.get("seniority_text", "")
    modality = (v.get("modality", "") or "").lower()
    location_text = (v.get("location_text", "") or "").lower()
    salary_text = v.get("salary_text", "")
    stack_text = (v.get("stack_text", "") or "").lower()
    posted_date_iso = v.get("posted_date_iso", "")

    if _is_blocked_company(company, portal=portal, company_id=company_id):
        return {"score": 0, "stars": 0, "breakdown": {}, "disqualified": "empresa en lista de bloqueo"}

    if _is_senior_disqualifying(title, seniority_text, stack_text):
        return {"score": 0, "stars": 0, "breakdown": {}, "disqualified": "vacante Senior/Lead/Staff/Principal — no aplica al perfil"}

    too_old, days_elapsed, date_note = _is_too_old(posted_date_iso, today=today)
    if too_old:
        return {
            "score": 0, "stars": 0, "breakdown": {},
            "disqualified": f"publicada hace {days_elapsed} días (máximo permitido: {MAX_DAYS_SINCE_POSTED})",
        }

    breakdown = {}

    # Stack técnico (35)
    strong_hits = sum(1 for k in STRONG_STACK if k in stack_text)
    good_hits = sum(1 for k in GOOD_STACK if k in stack_text)
    stack_score = min(35, strong_hits * 6 + good_hits * 2)
    breakdown["stack"] = stack_score

    # Seniority (20) — ya se descartaron los senior arriba
    if re.search(r"\b[1-5]\+?\s*(años|years)", seniority_text.lower()):
        seniority_score = 20
    else:
        seniority_score = 12
    breakdown["seniority"] = seniority_score

    # Ubicación/modalidad (20)
    amount = _extract_mxn_amount(salary_text)
    if "remoto" in modality or "remote" in modality:
        location_score = 20
    elif any(loc in location_text for loc in HYBRID_ONSITE_GOOD_LOCATIONS):
        location_score = 18
    elif any(loc in location_text for loc in CDMX_LOCATIONS):
        location_score = 15 if (amount and amount >= CDMX_SALARY_THRESHOLD_MXN) else 3
    elif location_text:
        location_score = 5
    else:
        location_score = 5
    breakdown["ubicacion"] = location_score

    # Salario (15)
    if "remoto" in modality or "remote" in modality:
        if amount is None or amount >= REMOTE_MIN_SALARY_MXN:
            salary_score = 15
        else:
            salary_score = 2
    else:
        if amount is None or (TARGET_RANGE_MIN_MXN <= amount <= TARGET_RANGE_MAX_MXN):
            salary_score = 12
        elif amount < TARGET_RANGE_MIN_MXN:
            salary_score = 4
        else:
            salary_score = 12
    breakdown["salario"] = salary_score

    # Señales de outsourcing puro no listado por nombre (5)
    outsourcing_signals = ["banco de cvs", "bolsa de trabajo para varios clientes", "staffing"]
    outsourcing_score = 0 if any(s in stack_text for s in outsourcing_signals) else 5
    breakdown["outsourcing"] = outsourcing_score

    # Idioma (5)
    if "inglés avanzado" in stack_text or "advanced english" in stack_text:
        if "llamadas" in stack_text or "daily calls" in stack_text or "clientes internacionales" in stack_text:
            language_score = 0
        else:
            language_score = 3
    else:
        language_score = 5
    breakdown["idioma"] = language_score

    total = sum(breakdown.values())

    if total < 65:
        return {"score": total, "stars": 0, "breakdown": breakdown, "disqualified": "score menor a 65", "date_warning": date_note}

    if total >= 91:
        stars = 5
    elif total >= 76:
        stars = 4
    else:
        stars = 3

    return {"score": total, "stars": stars, "breakdown": breakdown, "disqualified": None, "date_warning": date_note}


if __name__ == "__main__":
    from datetime import timedelta

    today = date.today()
    reciente = today - timedelta(days=3)
    vieja = today - timedelta(days=70)  # ej. mayo cuando "today" es julio

    ok = {
        "title": "Desarrollador Backend Java Mid",
        "company": "Empresa Ejemplo",
        "location_text": "Remoto",
        "modality": "remoto",
        "salary_text": "$40,000 MXN mensuales",
        "seniority_text": "3 años de experiencia",
        "stack_text": "java spring boot postgresql rest git",
        "portal": "linkedin",
        "posted_date_iso": reciente.isoformat(),
    }
    print("Vacante reciente y Mid:", score_vacancy(ok))

    lead_en_titulo = dict(ok, title="Lead Backend Developer", posted_date_iso=reciente.isoformat())
    print("Lead en el título (debe descartarse):", score_vacancy(lead_en_titulo))

    mid_con_companeros_senior = dict(
        ok,
        seniority_text="3 años de experiencia. Trabajarás apoyándote con compañeros seniors y con tu Lead de equipo.",
    )
    print("Mid pero menciona compañeros senior/lead (NO debe descartarse):", score_vacancy(mid_con_companeros_senior))

    vacante_ids = dict(ok, company="IDS Global")
    print("Empresa IDS (debe descartarse por lista negra):", score_vacancy(vacante_ids))

    vieja_pero_mid = dict(ok, posted_date_iso=vieja.isoformat())
    print("Publicada hace 70 días (debe descartarse):", score_vacancy(vieja_pero_mid))
