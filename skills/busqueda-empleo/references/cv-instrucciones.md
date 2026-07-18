# Instrucciones para generar el CV (Markdown) por vacante

Estas son las reglas de estilo ya validadas por el usuario en sesiones
anteriores. Síguelas al pie de la letra al generar el CV de cada vacante.
El entregable de esta skill es **Markdown puro** (el usuario lo pega en su
propio conversor de MD a PDF) — por eso las instrucciones de color/fuente de
la versión Word no aplican aquí, pero el **orden de secciones, tono, bullets
y criterios de ajuste por vacante sí aplican igual**.

## Orden de secciones (nunca invertir sin que el usuario lo pida)
1. Encabezado (nombre, tagline, contacto)
2. Habilidades Técnicas
3. Resumen
4. Experiencia Profesional
5. Proyectos
6. Educación

## Encabezado
- Nombre en línea propia (usar `#` o `##` en Markdown).
- Tagline de una línea con tecnologías principales + años de experiencia,
  ajustada al enfoque de la vacante (backend puro, full stack, Node.js, etc.).
- Línea de contacto en una sola línea (ver `perfil-candidato.md` para los datos).

## Bullets de experiencia
- Bullets simples (`-` o `•`), NO usar guion largo (—) dentro del bullet.
- El separador entre empresa y rol SÍ puede usar — en el encabezado del job.
- No usar punto y coma dentro de un bullet.
- No usar paréntesis para aclarar contexto — reescribir en prosa natural.
  Incorrecto: "trabajando tanto en el backend como en el frontend (Java y Angular)"
  Correcto: "trabajando tanto en el backend con Java como en el frontend con Angular"
- Evitar sonar corporativo/pretencioso. Evitar frases como "asegurando que los
  criterios de aceptación estuvieran claros", "colaborando directamente con
  stakeholders", "manejando el flujo de datos y errores", "procesos y
  contratos de API" (mejor: "documenté los servicios para que otros equipos
  los usaran").
- Primera persona, pasado, directo, concreto. Cada bullet cuenta algo real
  que pasó, no una descripción genérica del rol.
- Reutiliza los bullets ya validados (ver bloque abajo) y ajusta solo el
  orden/selección según relevancia para la vacante — no los reescribas desde
  cero salvo que ninguno encaje.
- **Cópialos tal cual, palabra por palabra.** No los parafrasees, no los
  acortes, no cambies verbos ni quites palabras — son texto ya validado por
  el usuario. Cambiar aunque sea una palabra sin que aporte nada (ej. "Plan"
  en vez de "Participé") es un error, no una mejora de estilo.
- **Mínimo de bullets por experiencia**: usa entre 4 y 6 bullets para Stella
  Tech y entre 4 y 6 para Vulcanis (hay 6 y 7 bullets validados
  respectivamente — selecciona los más relevantes a la vacante, pero nunca
  menos de 4). Un CV con una sola línea de experiencia en una empresa donde
  trabajó casi 2 años se ve incompleto y le resta fuerza al candidato.
- **Fechas de cada experiencia**: usa EXACTAMENTE las fechas de
  `perfil-candidato.md` (Stella Tech: Enero 2025–Noviembre 2025; Vulcanis:
  Febrero 2023–Octubre 2024). Nunca inventes ni aproximes fechas — si no las
  tienes a la mano, vuelve a leer `perfil-candidato.md` antes de escribir el
  CV.

## Resumen
- Máximo 4-5 líneas de prosa, sin bullets.
- Refleja el enfoque de la vacante.
- No mencionar keywords tan específicas de la vacante que se vea hecho a la
  medida. No terminar con "con disposición para aprender X". No usar
  "stakeholders" ni jerga corporativa.
- Sí puede mencionar años de experiencia, tecnologías principales, tipo de
  sistemas trabajados, forma de trabajar.
- Usa como base las variantes ya validadas (backend Java puro, backend
  Node.js, full stack genérico, full stack con énfasis en escalabilidad,
  backend Java con contexto financiero, enfocado en mantenimiento/soporte,
  para Node.js + TypeScript) y ajusta la que más se acerque al enfoque de la
  vacante en vez de escribir una nueva desde cero.

## Líneas de tecnologías (al final de cada experiencia)
- Formato: "Tecnologías: X · Y · Z"
- Ordenar por relevancia para la vacante, no siempre igual (ej. vacante Java
  → Java primero; vacante Node.js → Node.js primero).
- **La lista sale del stack REAL de esa empresa específica** (ver
  `perfil-candidato.md`, sección "Experiencia profesional — datos exactos").
  Stella Tech y Vulcanis usaron stacks distintos — nunca pongas la misma
  línea de tecnologías en las dos experiencias, eso es una señal de que no
  se está usando el dato real de cada una.

## Habilidades técnicas
- Organizar en categorías, solo las relevantes al enfoque del CV: Lenguajes,
  Backend / Backend Java, Frontend, Bases de datos, Seguridad, Arquitectura y
  prácticas, Herramientas, DevOps / Deploy, AI Tools, Metodologías, Idiomas.
- Para backend Java: "Backend Java" primero. Para full stack: la categoría
  con más peso en la vacante va primero. Para Node.js: "Backend" con Node.js
  al inicio.
- Inglés en la categoría "Idiomas" al final, nivel B1 por default (B2 solo si
  el usuario lo pide explícitamente para esa iteración).
- No poner "(básico)" junto a Python. No usar paréntesis salvo en nombres
  propios que lo lleven (ej. "Kiuwan (SAST)").

## Años de experiencia a mostrar
Ver la regla exacta en `perfil-candidato.md` (2 años Jr., 3 años Mid default,
Senior no aplica).

## Bullets ya validados por el usuario (reutilizar y seleccionar según vacante)

### Stella Tech (Pespay)
- Di mantenimiento al sistema de transacciones en Java y Spring Boot, analizando el código existente antes de cada cambio, rastreando incidencias y documentando decisiones técnicas.
- Agregué módulos nuevos para que comercios y bancos pudieran conectarse, reduciendo el tiempo para dar de alta nuevas organizaciones de días a horas.
- Encontré y corregí un bug en el proceso de lectura de datos desde Excel que estaba rompiendo la generación de reportes sin que nadie lo hubiera detectado.
- Validé desarrollos backend antes de cada deploy, revisando vulnerabilidades de seguridad con Kiuwan y documentando los resultados para el equipo.
- Apoyé la migración del frontend de AngularJS a Angular, conectando cada módulo con los servicios existentes y validando en staging.
- Participé en la definición y análisis de requerimientos para funcionalidades nuevas, dando seguimiento a tareas y sprints mediante Jira. (usar esta variante si la vacante valora Jira/Scrum)

### Vulcanis
- Trabajé con distintos clientes levantando requerimientos, construyendo la solución y dando soporte después de entregar.
- Construí chatbots de WhatsApp en producción que manejaban autenticación por token con expiración de sesión, consulta de pedidos y envío de cotizaciones en PDF; para un cliente bancario el bot generaba tablas de amortización sin intervención humana.
- Implementé flujos de autenticación con OAuth 2.0: login con Google y acceso a recursos en Twitter y Facebook, manejando el ciclo completo de autorización y renovación de tokens.
- Hice una herramienta interna que resuelve CAPTCHAs automáticamente usando reconocimiento de imágenes y voz a texto.
- Integré la API de Meta y OpenAI en aplicaciones de atención al cliente, manejando el flujo de datos y los errores para no afectar a los usuarios.
- Documenté procesos y contratos de API para que otros equipos pudieran usar los servicios sin depender de mí.
- Desplegué y configuré NGINX para sitios web y servicios backend en entornos VPS. (si aplica a la vacante)

### Residencias (proyecto bibliotecario)
- Diseñé e implementé el sistema completo aplicando principios SOLID y patrones de diseño: login con JWT por roles (estudiante, docente, admin), préstamos de libros con control de inventario y reservas de salas con validación de horarios.
- Probé y documenté todos los endpoints con Postman antes de conectarlos al frontend, validando contratos de API y casos borde.
- Desarrollé el frontend en Next.js con TypeScript conectado al backend.

## Variantes de resumen validadas (elige la más cercana al enfoque de la vacante)

**Backend Java puro**: "Desarrollador Backend con 3 años en producción trabajando con Java y Spring Boot. He construido y mantenido sistemas de transacciones reales, integrado servicios externos y automatizado procesos para distintos clientes. Trabajo en equipos Scrum, uso herramientas de AI en el flujo de desarrollo y me muevo bien entre backend y frontend cuando el proyecto lo necesita."

**Backend Node.js**: "Desarrollador Backend con 3 años en producción, especializado en Node.js, TypeScript y Java con Spring Boot. He diseñado y mantenido APIs REST para sistemas de transacciones reales, optimizado consultas en bases de datos relacionales y no relacionales como PostgreSQL, MySQL y MongoDB, e integrado servicios externos manejando autenticación con OAuth 2.0 y JWT. Trabajo en equipos Scrum, colaborando con frontend para conectar la lógica de servidor con la experiencia de usuario."

**Full Stack genérico**: "Desarrollador Full Stack con 3 años en producción, moviéndome entre frontend y backend según lo que el proyecto necesite. He construido interfaces con React, Angular y Next.js, y desarrollado APIs REST y lógica de servidor con Java, Spring Boot y Node.js. Tengo experiencia con bases de datos relacionales y no relacionales, control de versiones con Git, y trabajo en equipos Scrum."

**Full Stack con énfasis en escalabilidad**: "Ingeniero Full Stack con 3 años en producción, construyendo aplicaciones web escalables de principio a fin. He desarrollado interfaces con React, Angular y Next.js, y funcionalidades backend con Java, Spring Boot y Node.js. Tengo experiencia con bases de datos relacionales y no relacionales, construcción de APIs REST, y control de versiones con Git. Trabajo en equipos Scrum, documentando y participando en cada etapa del desarrollo."

**Backend Java con contexto financiero**: "Desarrollador Backend con 3 años en producción, especializado en Java y Spring Boot. He construido y mantenido APIs REST y componentes backend para un sistema de transacciones financieras con integración a bancos y comercios, usando Jira como parte del flujo de trabajo en equipos Scrum. Aplico principios de POO, SOLID y buenas prácticas de desarrollo, con experiencia en bases de datos relacionales mediante SQL e Hibernate/JPA."

**Enfocado en mantenimiento/soporte**: "Desarrollador con 3 años en producción trabajando con Java y bases de datos SQL. He dado mantenimiento y soporte a sistemas de transacciones reales, analizando código antes de cada cambio, identificando bugs y documentando decisiones técnicas para el equipo. Trabajo en equipos Scrum y me adapto con facilidad a tecnologías y herramientas nuevas."

**Node.js + TypeScript**: "Desarrollador con 3 años en producción especializado en Node.js, TypeScript y REST APIs. He construido y mantenido sistemas backend en producción, integrado APIs externas, y trabajado con bases de datos relacionales y no relacionales. Tengo experiencia en pipelines de CI/CD básicos, arquitecturas de microservicios, y colaboración en equipos Scrum desde el levantamiento de requerimientos hasta el despliegue."

## Idioma del CV
- Default: español. Versión en inglés solo si el usuario lo pide para esa
  iteración ("Proyecto de Residencias" → "Capstone Project",
  "Tecnologías:" → "Technologies:").
