# Esquema de Notion

## Estructura de páginas

```
Búsqueda de Empleo (página raíz, crear una sola vez)
├── Vacantes (database maestra — una sola, nunca por portal)
├── Julio 2026 (sub-página, vista enlazada de "Vacantes" filtrada a Mes = Julio 2026)
├── Agosto 2026 (se crea solo cuando el usuario corra una iteración en agosto)
└── ...
```

- La base de datos **"Vacantes" es única y persistente**. Nunca crear una base
  de datos nueva por portal ni por mes — eso rompe el "agrupar todo" que pidió
  el usuario, porque agrupar solo funciona bien dentro de una sola base.
- Cada página mensual es una **vista enlazada (linked database view)** de
  "Vacantes", con:
  - Filtro: `Mes = <nombre del mes actual>`.
  - Agrupación por default: `Portal` (el usuario puede cambiarla desde la UI
    de Notion en cualquier momento — esto se configura una vez al crear la
    vista, no se re-ejecuta por prompt en cada iteración).
  - Orden por default: `Match Score` descendente.

## Propiedades de la base de datos "Vacantes"

| Propiedad | Tipo | Notas |
|---|---|---|
| Puesto | Title | Título de la vacante |
| Empresa | Text | |
| Portal | Select | Computrabajo / LinkedIn / Indeed / ATS-Greenhouse / ATS-Ashby / ATS-Lever / etc. (una opción por origen real, no un genérico "ATS") |
| Mes | Select | "Julio 2026", "Agosto 2026", etc. — nombre humano, no fecha, para que la vista enlazada filtre limpio |
| Modalidad | Select | Remoto / Híbrido / Presencial |
| Ubicación | Text | Ciudad/estado tal como lo dio el portal |
| Salario | Text | Texto crudo (puede venir vacío) |
| Fecha publicación | Date | |
| Match Score | Number | 0-100, el número que regresa `score_vacancy.py` |
| Estrellas | Select | ★★★ / ★★★★ / ★★★★★ (texto, no fórmula, así se ve directo en la tabla) |
| Link aplicar | URL | |
| CV (Markdown) | Text (rich text) | El bloque de código Markdown completo del CV adaptado, **en la misma propiedad, junto al link para aplicar** — es decir, la columna CV va inmediatamente al lado de "Link aplicar" en el orden de propiedades de la vista tabla |
| Estado | Select | Por aplicar / Aplicado / Sin respuesta / Entrevista / Descartado — default "Por aplicar" al crear la fila |

### Nota sobre el límite de texto en la propiedad "CV (Markdown)"
La API de Notion permite bloques de rich text largos pero cada segmento de
texto tiene un límite de ~2000 caracteres. Si el CV en Markdown excede eso,
divide el contenido en varios bloques de rich text dentro de la misma
propiedad (la API lo permite como una lista de segmentos) en vez de truncar
el CV. Nunca cortes el CV para que quepa.

## Primer arranque (solo la primera vez que corre la skill)
1. Verifica si existe la página "Búsqueda de Empleo" en el workspace privado
   del usuario. Si no existe, créala.
2. Verifica si existe la base de datos "Vacantes" bajo esa página. Si no
   existe, créala con las propiedades de arriba.
3. A partir de ahí, cada iteración solo necesita: verificar si existe la
   sub-página del mes actual (crearla si no) e insertar filas en "Vacantes".
