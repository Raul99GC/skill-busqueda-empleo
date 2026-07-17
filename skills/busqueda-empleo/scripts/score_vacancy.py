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
    "location_text": "...",      # ciudad/estado tal como lo dio el portal
    "modality": "remoto|hibrido|presencial|",
    "salary_text": "...",        # texto crudo del salario, puede venir vacío
    "seniority_text": "...",     # texto crudo de años/nivel pedido
    "stack_text": "...",         # descripción completa / requisitos, para buscar keywords
    "portal": "...",
}

Este script NO decide qué actor de Apify llamar ni cómo escribir en Notion —
solo el número. La skill (SKILL.md) es responsable de orquestar todo lo demás.
"""

import re

BLOCKLIST_COMPANIES = {
    "bairesdev", "globant", "softtek", "tcs", "tata consultancy services",
    "cognizant", "wipro", "hcltech", "infosys", "tech mahindra", "luxoft",
    "encora", "wizeline", "capgemini", "softserve", "itransition", "motive",
    "ntt data",
}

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


def _is_senior_disqualifying(seniority_text):
    t = (seniority_text or "").lower()
    if "senior" in t or "sr." in t or re.search(r"\b(5|6|7|8|9|10)\+?\s*(años|years)", t):
        return True
    return False


def _is_blocked_company(company):
    c = (company or "").lower()
    return any(b in c for b in BLOCKLIST_COMPANIES)


def score_vacancy(v):
    company = v.get("company", "")
    seniority_text = v.get("seniority_text", "")
    modality = (v.get("modality", "") or "").lower()
    location_text = (v.get("location_text", "") or "").lower()
    salary_text = v.get("salary_text", "")
    stack_text = (v.get("stack_text", "") or "").lower()

    if _is_blocked_company(company):
        return {"score": 0, "stars": 0, "breakdown": {}, "disqualified": "empresa en lista de bloqueo"}

    if _is_senior_disqualifying(seniority_text):
        return {"score": 0, "stars": 0, "breakdown": {}, "disqualified": "vacante senior / 5+ años"}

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
        return {"score": total, "stars": 0, "breakdown": breakdown, "disqualified": "score menor a 65"}

    if total >= 91:
        stars = 5
    elif total >= 76:
        stars = 4
    else:
        stars = 3

    return {"score": total, "stars": stars, "breakdown": breakdown, "disqualified": None}


if __name__ == "__main__":
    example = {
        "title": "Desarrollador Backend Java Mid",
        "company": "Empresa Ejemplo",
        "location_text": "Remoto",
        "modality": "remoto",
        "salary_text": "$40,000 MXN mensuales",
        "seniority_text": "3 años de experiencia",
        "stack_text": "java spring boot postgresql rest git",
        "portal": "linkedin",
    }
    print(score_vacancy(example))
