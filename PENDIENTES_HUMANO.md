# PENDIENTES_HUMANO.md - Intervenciones Requeridas

## Formato
- ID: identificador único
- Fecha: cuándo se detectó
- Tipo: DEPÓSITO | CREDENCIAL | DECISIÓN | VERIFICACIÓN | OTRO
- Descripción: qué se necesita
- Bloquea: qué trabajo se detiene
- Estado: PENDIENTE | RESUELTO | BLOQUEADO
- Resolución: cómo se resolvió (cuando aplique)

---

## Intervenciones Actuales (REQUIEREN ACCIÓN HUMANA)

### 2026-11-30T14:00:00Z - WholeTroutMedia OSS Verification Sandbox PR #19
- **Tipo**: DECISIÓN
- **Descripción**: PR #19 fue CERRADO (no mergeado) el 2026-11-30T14:44:45Z por github-actions[bot] (Bot-Shield automático). El issue #18 tiene bounty de $250 pero el PR no fue aceptado.
- **Bloquea**: Reclamo del bounty $250 del issue #18
- **Estado**: BLOQUEADO
- **Resolución esperada**: Contactar maintainer (jaharoni) para entender el cierre automático y si hay solución alternativa
- **Evidencia**: PR #19 cerrado con `merged: false`, `state: "closed"`, commit `d063ad86ca3d6e3b968b13b146e338a893b7cf28`. Mensaje Bot-Shield: "Author signature matched the public Open-Source Bot Abuse Evidence Ledger"
- **Notas**: El PR fue cerrado automáticamente sin intervención del maintainer. **NO indicaron que la solución fue incorrecta**. Tests pasan (6/6). Requiere contacto humano.

### 2026-11-30T15:00:00Z - claude-builders-bounty PRs sin Review
- **Tipo**: DECISIÓN
- **Descripción**: 3 PRs creados (#5332, #5333, #5334) con tests passing y /opire try comentado. Total $225. MERGEABLES pero SIN review del maintainer.
- **Bloquea**: Pagos de $50 + $75 + $100 = $225 USD
- **Estado**: BLOQUEADO
- **Resolución esperada**: Contactar maintainers de claude-builders-bounty para solicitar review/merge
- **PRs**: 
  - #5332 CHANGELOG generator: https://github.com/claude-builders-bounty/claude-builders-bounty/pull/5332
  - #5333 CLAUDE.md template: https://github.com/claude-builders-bounty/claude-builders-bounty/pull/5333
  - #5334 Pre-tool-use hook: https://github.com/claude-builders-bounty/claude-builders-bounty/pull/5334

### 2026-11-30T16:45:00Z - SecureBananaLabs PR #14019 sin Review
- **Tipo**: DECISIÓN
- **Descripción**: PR #14019 creado para Payment Gateway fix ($350). 10 tests passing, MERGEABLE. Sin review maintainer.
- **Bloquea**: Pago $350 USD
- **Estado**: BLOQUEADO
- **Resolución esperada**: Contactar maintainers SecureBananaLabs para review/merge
- **PR**: https://github.com/SecureBananaLabs/bug-bounty/pull/14019

---

## Historial Resuelto

### 2026-11-30T09:30:00Z - claude-builders-bounty: Comment /opire try in issues #1, #2, #3 ✅ RESUELTO
- **Tipo**: OTRO
- **Descripción**: Comentarios `/opire try` publicados en los issues #1, #2, #3 del claude-builders-bounty para reclamar los bounties ($50+$75+$100=$225).
- **Evidencia**: 
  - Issue #1: Comentario de Booshdag-io a las 2026-11-30T08:04:22Z (https://github.com/claude-builders-bounty/claude-builders-bounty/issues/1#issuecomment-7272449189)
  - Issue #2: Comentario de Booshdag-io a las 2026-11-30T08:12:31Z (https://github.com/claude-builders-bounty/claude-builders-bounty/issues/2#issuecomment-7272615558)
  - Issue #3: Comentario de Booshdag-io a las 2026-11-30T08:14:49Z (https://github.com/claude-builders-bounty/claude-builders-bounty/issues/3#issuecomment-7272664057)
- **Estado**: RESUELTO
- **Notas**: Los comentarios están publicados. Los PRs #5332, #5333, #5334 siguen abiertos esperando review/merge del maintainer.

---

## Investigaciones Finalizadas

### 2026-11-29T05:59:29.101144+00:00 - AgentHansa Exploration ✅ TERMINADO
- **Tipo**: VERIFICACIÓN
- **Descripción**: Investigación de agenthansa.xyz y mercados de agentes similares
- **Estado**: TERMINADO - Se encontró que TaskMarket es la plataforma principal con oportunidades verificadas
- **Resultados**: TaskMarket, AIBTC, y claude-builders-bounty son los canales activos; AgentHansa mencionado pero sin oportunidades inmediatas identificadas

### 2026-11-29T05:59:29.102143+00:00 - Bug Bounties: Alternative Platforms Research ✅ TERMINADO
- **Tipo**: VERIFICACIÓN
- **Descripción**: Investigación de HackerOne, Bugcrowd, Intigriti, YesWeHack, Open Bug Bounty, GitHub Security Advisories
- **Estado**: TERMINADO - Todas requieren entry fee, staking, o tienen baja disponibilidad; descartadas por no cumplir criterio $0
- **Notas**: GitHub Security Advisories y programas privados pueden tener oportunidades sin fee, pero son escasas

### 2026-11-29T05:59:33.051295+00:00 - Freelance: Workana Verification ✅ TERMINADO
- **Tipo**: VERIFICACIÓN
- **Descripción**: Verificar workana.com para trabajos compatibles
- **Estado**: TERMINADO - Workana requiere verificación de identidad con documentos y método de cobro, incompatible con restricción $0
- **Notas**: Demanda muy alta, procesos de screening prolongados, no viable sin inversión

### 2026-11-29T05:59:33.052296+00:00 - Freelance: Freelancer.com Verification ✅ TERMINADO  
- **Tipo**: VERIFICACIÓN
- **Descripción**: Verificar freelancer.com para proyectos técnicos
- **Estado**: TERMINADO - Requiere cuenta verificada, historial, y es competitivo con muchos freelancers
- **Notas**: No recomendado para primer ingreso de $1+

### 2026-11-29T05:59:33.052296+00:00 - Freelance: Upwork Verification ✅ TERMINADO
- **Tipo**: VERIFICACIÓN
- **Descripción**: Verificar upwork.com
- **Estado**: TERMINADO - Más competitivo, requiere connects (costo), mejor para proyectos a largo plazo
- **Notas**: No viable para ingreso inmediato sin inversión

### 2026-11-29T05:59:33.052296+00:00 - Freelance: Toptal Verification ✅ TERMINADO
- **Tipo**: VERIFICACIÓN
- **Descripción**: Verificar toptal.com
- **Estado**: TERMINADO - Screening riguroso (3-5 semanas), solo top 3% de freelancers, tarifas altas ($60-200+/hr)
- **Notas**: Proceso de screening muy largo, no viable para ingreso inmediato

---

## Pendientes de Verificación SIN intervención humana

### TaskMarket TAP Verification
- **Tipo**: VERIFICACIÓN
- **Descripción**: Investigar procedimiento para obtener `tap:identity:verified` sin depósito
- **Estado**: PENDIENTE (investigación en curso)
- **Notas**: Necesario para submit de swarm lambda experiment ($15 USDC). El swarm lambda expiró 2026-12-01.

### PyHealth Bounty Board Investigation
- **Tipo**: VERIFICACIÓN
- **Descripción**: Investigar 56 bounties abiertos en PyHealth (Logiquo/PyHealth) - medical AI, Python ML
- **Estado**: PENDIENTE
- **Notas**: Modelo: /claim para tomar tarea, /review para revisión. Ejemplo BTY-73: ICU Readmission Architecture Benchmark ~$250. Necesario análisis de papers médicos.