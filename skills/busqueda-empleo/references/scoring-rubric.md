# Rubric de match score (0-100)

El score se calcula sumando puntos por categoría (máximo 100). Úsalo vía
`scripts/score_vacancy.py`, no lo inventes libremente — así dos corridas de
la misma vacante dan el mismo número.

## Categorías y peso máximo

| Categoría | Peso máx | Cómo se evalúa |
|---|---|---|
| Stack técnico | 35 | % de tecnologías del perfil que aparecen en la vacante (Java, Spring Boot, Node.js, TypeScript, React, Angular, PostgreSQL/MySQL/MongoDB, REST, Git). Bonus si pide explícitamente lo que el candidato ya domina fuerte (Java+Spring o Node+TS). |
| Seniority | 20 | Jr/Mid mencionado o implícito por años (1-5) = 20. Ambiguo/no especificado = 12. **Senior, Lead, Staff, Principal, Architect (en título O en descripción) o 5+ años explícito = descalificar antes del score** (no llega aquí). |
| Ubicación/modalidad | 20 | Remoto = 20. Híbrido/presencial en NL, Guadalajara, Tijuana, Puebla o Yucatán = 18. CDMX/Edo. Méx con sueldo ≥ umbral (ver perfil-candidato.md) = 15. CDMX/Edo. Méx sin cumplir umbral o sin sueldo declarado = 3. Otra ciudad no listada = 5. |
| Salario | 15 | Remoto y ≥ $18,000 MXN o sin declarar = 15. Remoto declarado por debajo de $18,000 MXN = 2. Presencial/híbrido dentro de rango objetivo ($35k-$50k MXN) o sin declarar = 12. Presencial/híbrido declarado bajo = 4. |
| Empresa evitar tipo B (outsourcing puro no listado por nombre pero con señales: "banco de CVs", "bolsa de trabajo para varios clientes", "staffing") | 5 | 5 si no hay señales de outsourcing puro, 0 si las hay. Las empresas de la lista negra por nombre ya se filtran antes y ni siquiera llegan a scoring. |
| Idioma | 5 | No pide inglés o pide básico/intermedio = 5. Pide avanzado pero no menciona llamadas diarias = 3. Pide avanzado + llamadas diarias con clientes internacionales = 0. |

Suma máxima = 100.

## Descalificación por antigüedad (antes del score, igual que empresa bloqueada y seniority)
Si `posted_date_iso` está a más de 7 días de la fecha real del sistema
(obtenida con `date +%F`, nunca por criterio del modelo), la vacante se
descarta y no llega a scoring. Ver `_is_too_old()` en `score_vacancy.py`.

## Corte de registro
- **Score < 65 → no se registra en Notion, no se genera CV.**
- Score ≥ 65 → se registra y se genera CV.

## Estrellas (solo visual, no es un criterio adicional de filtrado)
- 65–75 → ★★★
- 76–90 → ★★★★
- 91–100 → ★★★★★
