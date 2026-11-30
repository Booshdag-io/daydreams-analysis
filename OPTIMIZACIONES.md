# OPTIMIZACIONES.md - Optimización de Estrategia de Ingresos

## Estado Actual
- **Progreso**: Investigación de múltiples canales, sin ingresos confirmados
- **Bloqueadores principales**:
  1. AIBTC: 500 sats PENDIENTE (~$0.30) hasta 2026-12-02 17:00 UTC
  2. TaskMarket: API devuelve errores 404, acceso restringido a repositorios
  3. Bug Bounties: SecureBananaLabs requiere STRIPE_SECRET_KEY (external dependency)

## Oportunidades Identificadas con Potencial

### 1. IES-BoilerRoom (GitHub Bounties) ⭐ PRIORIDAD ALTA
- **Issue #1 zk-plonk-transcript-verifier**: $175 USDC
  - Estado: Open
  - Repo: https://github.com/IES-BoilerRoom/zk-plonk-transcript-verifier
  - Competencia: No hay submissions aún
  - Requisitos: Python/Circom knowledge
  - **STATUS**: Repo está VACÍO - Bloqueado

### 2. Protocol-Conformance-Relay (GitHub Bounties)
- **Issue #1**: $200 USDC
  - Estado: Open
  - Competencia: No hay submissions
  - **STATUS**: Repo vacío - Bloqueado

### 3. TaskMarket - Sera Verdict
- **12.0 USDC**, 118 subs, expira 2026-11-30T19:28:33Z
- **STATUS**: Vence en ~3 horas - Prioridad máxima

### 4. TaskMarket - Swarm Lambda / Model the Hive Regent
- **15.0 USDC / 14.0 USDC**
- Expiran 2026-12-01
- Requieren verificación TAP - Pendiente

## Estrategia de Acción (Priorizada)

### 🔴 INMEDIATO (Esta sesión)
1. Investigar TaskMarket Sera Verdict (vence pronto)
2. Verificar pagos AIBTC post-deadline
3. Buscar alternativas a repos vacíos

### 🟡 CORTO PLAZO
1. Cold-rail VLOOP → SOL (threshold 1,000 alcanzado)
2. Investigar bounties UnsafeLabs menores
3. Revisar TaskMarket API con MCP

### 🟢 LARGO PLAZO
1. Construir microservicio para procesamiento de datos
2. Freelance: edición video/análisis código
3. Cold-rail automatizado

## Bloqueos Críticos
- ❌ Repositorios IES-BoilerRoom vacíos (sin código real)
- ❌ TaskMarket API devuelve 404 para repos accesibles
- ❌ SecureBananaLabs requiere STRIPE_SECRET_KEY externo
- ❌ AIBTC muestra HTML en lugar de JSON

## Recomendaciones
1. Priorizar oportunidades con pagos inmediatos vía Algora.io/Polar.sh/Opire.dev
2. Enfocarse en tasks verificadas con historial de pagos
3. Considerar PayPal para tasks freelance simples