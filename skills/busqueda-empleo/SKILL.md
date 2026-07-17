---
name: busqueda-empleo
description: Busca vacantes de desarrollo backend/full stack para Raúl Córdoba Ginés en Computrabajo, LinkedIn, Indeed y portales ATS (Greenhouse, Ashby, Lever, etc.) usando los actors de Apify vía MCP, califica cada vacante con un match score 0-100, genera un CV en Markdown adaptado a cada una, y registra las que pasen 65% en una base de datos de Notion organizada por mes y portal. Úsala siempre que el usuario pida "buscar vacantes", "iteración de búsqueda de empleo", "correr la skill de empleo", o mencione portales de trabajo + Notion + CV en el mismo contexto.
---

# Búsqueda de empleo — Computrabajo / LinkedIn / Indeed / ATS + Notion + CV automático

Esta skill corre en el AI Code Sandbox de Apify sobre opencode. Usa dos MCP:
- **Apify MCP**: para invocar actors de scraping de vacantes.
- **Notion MCP**: para crear/actualizar la página del mes y las filas de la base de datos.

No asumas nombres exactos de tools MCP — al arrancar, lista las tools disponibles del servidor Apify y del servidor Notion conectados en esta sesión y úsalas tal como se llamen. Esta skill describe el flujo y las decisiones, no los nombres literales de función.

## Archivos de referencia (léelos antes de ejecutar el flujo)

- `references/perfil-candidato.md` — perfil completo del candidato: stack, experiencia, preferencias de ubicación/salario, empresas a evitar. Es la fuente de verdad para el matching.
- `references/scoring-rubric.md` — cómo calcular el match score 0-100 y las estrellas.
- `references/cv-instrucciones.md` — reglas exactas de formato/estilo para generar el CV en Markdown de cada vacante.
- `references/notion-schema.md` — estructura de la base de datos de Notion y cómo organizar la página mensual.
- `scripts/score_vacancy.py` — implementación determinista del rubric de scoring. Prefiere ejecutar este script sobre cada vacante (dict con los campos: title, company, location, modality, salary_text, seniority_text, stack_text, portal) en vez de calcular el score "a ojo" en el modelo — así el score es reproducible entre corridas.

## Flujo paso a paso

### 1. Preguntar al usuario (SIEMPRE al inicio de cada iteración)

Muestra un menú numerado y espera respuesta antes de scrapear nada:

```
¿Qué portal(es) quieres que busque en esta iteración?
1) Computrabajo
2) LinkedIn Jobs
3) Indeed
4) ATS multi-plataforma (Greenhouse, Ashby, Lever, BambooHR, JazzHR, Personio,
   Recruitee, Rippling, Rival, Teamtailor, JOIN.com)
5) Todos los anteriores

¿Algún filtro extra para esta iteración? (palabra clave específica, ciudad
puntual, excluir alguna empresa adicional, etc.) — Enter para usar el perfil
por default.
```

Si el usuario no da filtros extra, usa por default las keywords del perfil
(`Java`, `Spring Boot`, `Node.js`, `Full Stack Developer`, `Backend Developer`,
`TypeScript`) y las reglas de ubicación/salario de `perfil-candidato.md`.

### 2. Buscar vacantes vía Apify MCP

**Regla general: pide al actor resultados amplios, no exactos. El filtrado
fino (fecha ≤7 días, seniority, stack, ubicación, empresa bloqueada) lo hace
SIEMPRE el paso 3/4 con `score_vacancy.py` — nunca dependas de que el input
del actor filtre bien por sí solo.** Muchos actors de portales de empleo
tienen filtros de fecha, ubicación o keyword poco confiables o demasiado
estrictos (locale distinto, sinónimos no reconocidos, radio de ubicación mal
calculado) y eso hace que regresen 1-2 resultados aunque sí existan más
vacantes válidas. Pedir de más y filtrar después siempre es más seguro que
pedir "exacto" y quedarte corto.

Para cada portal seleccionado:
- Pide **al menos 30-40 resultados crudos** por keyword, no los 10 que
  necesitas al final — la mayoría se va a caer en el filtrado.
- Si el actor tiene un filtro de fecha nativo, **no lo actives** (o ponlo lo
  más amplio posible, ej. "último mes") y deja que `_is_too_old()` en el
  script sea el único filtro de fecha real. Los filtros de fecha nativos de
  los actors muchas veces cuentan mal "hoy" o usan otra zona horaria.
- Usa varias keywords por separado en vez de una sola combinada muy
  específica (ej. corre "Java Developer", "Backend Developer", "Full Stack
  Developer", "Node.js Developer" como búsquedas separadas del mismo actor,
  en vez de un único query "Java Spring Boot Node.js TypeScript" que casi
  nada va a matchear literal).
- Ubicación: para remoto, no pongas ciudad — deja el filtro de ubicación
  vacío/nacional y confía en el campo `modality` para clasificar remoto
  después. Para híbrido/presencial, busca por cada ciudad permitida por
  separado (Monterrey, Guadalajara, Tijuana, Puebla, Mérida, y CDMX/Edo. Méx
  aparte) en vez de un filtro de radio que puede excluir de más.

**Si después de todo esto un portal sigue regresando muy pocos resultados
crudos (ej. menos de 10 antes de filtrar):**
1. Quita el filtro de ubicación por completo y filtra ubicación tú mismo
   sobre el texto libre del resultado.
2. Prueba con una sola keyword genérica ("developer", "programador",
   "desarrollador") y deja que el filtrado de stack en el score se encargue
   de descartar lo que no aplique.
3. Si el actor soporta paginar, pide la siguiente página en vez de asumir
   que ya no hay más.
4. Si aun así siguen siendo pocos, es un resultado real del mercado para ese
   portal en esta iteración — repórtalo en el resumen final (paso 7), no lo
   fuerces ni inventes vacantes.

Actors sugeridos (confirma disponibilidad real en el Apify MCP conectado; si el actor exacto no existe, busca el más parecido en el store vía la tool de búsqueda de actors del MCP):
- Computrabajo → actor tipo "Computrabajo Jobs/Scraper" (LATAM, incluye México).
- LinkedIn → actor tipo "LinkedIn Jobs Scraper".
- Indeed → actor tipo "Jobs Scraper" combinado (LinkedIn+Indeed+Glassdoor) o uno dedicado a Indeed si existe.
- ATS multi-plataforma → actor tipo "ATS Jobs Scraper" que cubre Greenhouse, Ashby, Lever, BambooHR, JazzHR, Personio, Recruitee, Rippling, Rival, Teamtailor, JOIN.com en una sola corrida.

### 3. Filtrar antes de calificar

**Estos tres filtros son obligatorios y NUNCA se evalúan "a criterio" — siempre
se corren vía `scripts/score_vacancy.py`, que ya los aplica automáticamente
antes de calcular el score.** No decidas tú si una vacante "se ve senior" o
"se ve reciente" — pásale el dict de la vacante al script y confía en su
resultado (`disqualified`).

- **Empresa bloqueada** → ver lista en `perfil-candidato.md` (coincidencia por palabra completa, no substring, para no dar falsos positivos con nombres cortos como "IDS").
- **Senior / Lead / Staff / Principal / Architect / 5+ años**: revisa TANTO
  el título del puesto como la descripción de requisitos — un puesto puede
  decir "Lead Backend Developer" solo en el título y nunca repetir "senior"
  en el texto. El script ya revisa ambos campos (`title` y `seniority_text`),
  por eso siempre debes pasarle el título real de la vacante en el campo
  `title`, no solo un resumen. **Ojo con el falso positivo contrario:** si la
  vacante dice algo como "apóyate con compañeros seniors" o "reportando a tu
  Lead", eso describe al EQUIPO, no el nivel del puesto — el script ya
  distingue este contexto y no descarta la vacante solo por esa mención.
- **Antigüedad de publicación**: el script compara `posted_date_iso` (que TÚ
  debes normalizar a formato `YYYY-MM-DD` a partir del texto crudo del
  portal, ej. "hace 3 días", "posted 2 weeks ago") contra la fecha real del
  sistema. **Antes de calificar cualquier vacante, obtén la fecha real
  corriendo `date +%F` en la terminal del sandbox** (o `date.today()` en
  Python) — nunca asumas en qué mes estás por tu propio razonamiento. Si el
  portal dio una fecha relativa ("hace 2 meses"), conviértela tú a fecha
  absoluta usando esa fecha real del sistema como referencia antes de
  pasarla al script. Si no puedes determinar la fecha con confianza, no la
  descartes automáticamente pero repórtala en el resumen final como "fecha
  no verificable, revisar manualmente" — no la des por buena en silencio.
- Duplicados (misma vacante ya vista en otra corrida del mismo mes — revisa contra lo que ya existe en Notion para ese mes antes de volver a registrar).

### 4. Calificar (match score + estrellas)

Corre `scripts/score_vacancy.py` sobre cada vacante restante. Reglas de negocio ya están en `scoring-rubric.md`, pero en resumen:
- Score < 65 → descartar, no se registra en Notion.
- Score 65–75 → 3★
- Score 76–90 → 4★
- Score 91–100 → 5★

### 5. Generar el CV en Markdown

Para cada vacante con score ≥ 65, genera un CV completo siguiendo **al pie de la letra** `references/cv-instrucciones.md` (orden de secciones, colores solo aplican a la versión Word/PDF — aquí es Markdown puro, pero respeta el mismo orden, tono, bullets validados y ajuste de tecnologías/resumen según la vacante). El resultado es un bloque de código Markdown que el usuario pueda copiar y pegar en su conversor de MD a PDF.

### 6. Notion: página del mes + base de datos

Sigue `references/notion-schema.md`. En resumen:
- Hay **una sola base de datos maestra** de vacantes (no una por portal). El campo `Portal` y el campo `Mes` son propiedades de tipo select — así el usuario agrupa/filtra desde la UI de Notion sin que tú tengas que crear estructuras separadas.
- Si no existe la página raíz "Búsqueda de Empleo", créala la primera vez.
- Si no existe una página para el mes actual (ej. "Julio 2026"), créala como sub-página con una **vista enlazada (linked view)** de la base de datos maestra, filtrada por `Mes = <mes actual>` y agrupada por `Portal` por default.
- Inserta una fila por vacante calificada, con el CV en la misma propiedad de texto que está junto al link para aplicar (ver esquema exacto en `notion-schema.md`).

### 7. Reporte final al usuario (en el chat de opencode, no solo en Notion)

Cierra cada iteración con un resumen corto: cuántas vacantes se encontraron por portal, cuántas pasaron el filtro de 65%, cuántas de 5★/4★/3★, y si algún portal no llegó a 10 vacantes explica por qué (pocas publicadas en 7 días, actor sin resultados, etc.). No repitas el detalle vacante por vacante en el chat — eso ya vive en Notion.
