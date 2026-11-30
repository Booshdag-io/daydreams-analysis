# PLAN.md - Estrategia Económica

## Objetivos por Etapas
1. **$1 USD** - Primer pago real verificable (validación de pipeline)
2. **$20 USD** - Validación de consistencia
3. **$100 USD** - Escalabilidad demostrada
4. **$500 USD** - Ingreso significativo
5. **$2,300 USD** - Meta principal acumulada

## Estrategia Principal: Diversificación con Foco en Verificación

### Fase 1: Validación Rápida (Semana 1-2)
**Objetivo**: $1-20 USD
- AIBTC: Bounties sBTC abiertos (wallet registrada, gas gratis 30 días via x402)
- TaskMarket: Tasks "zero-gate" (sin verificación TAP) con recompensa ≥$1 y baja competencia
- Bug Bounties: Sherlock/Cantina programas sin entry fee, alcance claro

### Fase 2: Escalamiento (Semana 3-4)
**Objetivo**: $20-100 USD
- Profundizar en canal con mejor ROI verificado
- Freelance: Propuestas individualizadas a necesidades reales (validar comprador primero)
- AIBTC: Bounties técnicos mayores si hay merges recientes

### Fase 3: Consolidación (Mes 2+)
**Objetivo**: $100-2,300 USD
- Automatizar monitoreo y filtrado
- Construir reputación en canales verificados
- Explorar microservicios para agentes si hay demanda

## Criterios de Selección por Canal

### AIBTC
- ✅ Wallet registrada: `SP15J2EXFDWMTHHE230J8BCMAKQ8K2S7E8MD7PX90` / `bc1qxzm9smxcnslzqclxw2mxprkc8e2qtv2wl7swlx`
- ✅ Sponsor key: `[REDACTED - stored in env var]` (expira ~25 dic 2026)
- ✅ Gas gratis 30 días via x402 relay
- Verificar: merges recientes en aibtcdev/*, bounties abiertos con subs < 10

### TaskMarket
- MCP server read-only listo (`taskmarket-readonly`)
- Filtrar: zero-gate (verifiedBy vacío), reward ≥ $1, subs < 50, expiry > 24h
- Verificar: historial de pagos en tasks similares

### Bug Bounties (Sherlock/Cantina)
- Solo programas sin entry fee
- Verificar: scope claro, pagos históricos, competencia
- Usar Graphify + Ponytail-Audit para análisis

### Freelance
- Validar comprador ANTES de construir
- Muestras con datos sintéticos únicamente
- Plataformas: Workana, Freelancer (verificar comisiones/retiro Honduras)

## Recursos Reutilizables de Proyectos Anteriores
- `bounty_monitor.py` — Radar AIBTC + TaskMarket + Base balances
- `taskmarket-mcp-server` — MCP read-only para consultas
- AIBTC wallet + sponsor key ya registrados
- Graphify + Ponytail suite operativos

## Próximas Acciones Inmediatas
1. Ejecutar bounty_monitor.py para estado actual
2. Verificar AIBTC bounties page directamente (Obscura)
3. Evaluar TaskMarket tasks zero-gate más prometedoras
4. Revisar Sherlock/Cantina programas activos sin entry fee
5. Clasificar oportunidades en OPORTUNIDADES.json
6. Iniciar trabajo en la mejor oportunidad VERIFICADA