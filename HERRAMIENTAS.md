# HERRAMIENTAS.md - Herramientas Disponibles y Funcionamiento Comprobado

## OpenCode + FreeLLMAPI
- **Modelo**: freellmapi/auto (enrutamiento automático)
- **Config**: `C:\Users\dyate\.config\opencode\opencode.jsonc`
- **Skills path**: `C:\Users\dyate\Pictures\Open Code $$\.opencode\skills`
- **Estado**: ✅ Operativo
- **Nota**: Cambio por cuota no verificado experimentalmente

## Obscura MCP
- **Versión**: 0.2.7
- **Transporte**: stdio
- **Comando**: `npx -y @obscura/mcp-server`
- **Capabilities probadas**: navigate, snapshot, screenshot, click, fill, scroll, wait, search, extract, evaluate, links, interactive_elements
- **External URLs**: ✅ Funciona (probado api.github.com, example.com)
- **Estado**: ✅ Operativo

## Git / GitHub CLI
- **Git**: 2.56.0.windows.1
- **gh**: 2.103.3
- **Auth**: Booshdag-io (token GH_TOKEN)
- **Scopes**: `repo` ✅ | `read:org` ❌ (no requerido por ahora)
- **Rate limits**: Core 4,990/5,000 | Search 30/30 | GraphQL 5,000/5,000
- **Operaciones probadas**: search issues, commit history, PRs, comments
- **Estado**: ✅ Operativo

## Python
- **Versión**: 3.12.8
- **Scripts probados**: `bounty_monitor.py` ✅ (AIBTC + TaskMarket + Base balances)
- **Dependencias**: requests, web3, eth_account (instaladas)
- **Estado**: ✅ Operativo

## Node.js
- **Versión**: v24.16.0
- **MCP Server**: `taskmarket-mcp-server` compilado (`src/index.js`) ✅
- **Package manager**: npm (disponible)
- **Estado**: ✅ Operativo

## FFmpeg
- **Versión**: 9.0.2
- **Estado**: ✅ Operativo

## Graphify
- **Skill**: Cargado via skill tool ✅
- **Pipeline probado**: Ingest → Build → Communities → Export
- **Output**: `graphify-out/` (graph.json, graph.html, GRAPH_REPORT.md)
- **Último run**: 50 nodos, 95 edges, 11 comunidades
- **Estado**: ✅ Operativo

## Ponytail Suite
| Skill | Estado | Nivel |
|-------|--------|-------|
| ponytail | ✅ Cargado | full (default) |
| ponytail-audit | ✅ Cargado | - |
| ponytail-review | ✅ Cargado | - |
| ponytail-debt | ❌ No descubierto | - |
| i-have-adhd | ✅ Cargado | NO ACTIVAR en autónomo |

- **Ubicación proyecto**: `C:\Users\dyate\Pictures\Open Code $$\.opencode\skills\`
- **Ubicación global**: `C:\Users\dyate\.config\opencode\skills\` (ponytail-debt aquí)
- **Problema conocido**: skill tool cachea al inicio de sesión; ponytail-debt no detectado

## Recursos Reutilizables (Proyecto Hydogen$)
| Recurso | Ubicación | Estado |
|---------|-----------|--------|
| bounty_monitor.py | `C:\Users\dyate\Documents\Hydogen$\bounty_monitor.py` | ✅ Funcional |
| bounty_monitor_state.json | `C:\Users\dyate\Documents\Hydogen$\bounty_monitor_state.json` | ✅ Datos 2026-11-27 |
| taskmarket-mcp-server | `C:\Users\dyate\Documents\Hydogen$\taskmarket-mcp-server\` | ✅ Compilado |
| AIBTC wallet + sponsor key | `C:\Users\dyate\Documents\Hydogen$\AIBTC_*.json` | ✅ Registrada |
| AIBTC bounties clonados | `C:\Users\dyate\Documents\Hydogen$\bounties\aibtc-7k\` | ✅ jing-contracts-v3, pillar-wallets-xyz |
| Bug bounty research | `C:\Users\dyate\Documents\Hydogen$\bounties\immunefi\` | ✅ alchemix-v3, zest-v2-contracts |
| plan.md previo | `C:\Users\dyate\Documents\Hydogen$\plan.md` | ✅ Referencia |

## Codex Project (Pendiente Extracción)
- `C:\Users\dyate\Documents\Codex\2026-10-30\...\outputs.zip` (33MB)
- `C:\Users\dyate\Documents\Codex\2026-10-30\...\work.zip` (517MB)
- **Acción**: Extraer y auditar cuando haya tiempo

## Monitoreo Periódico (Por Implementar)
- Script Python/PowerShell para checks automáticos
- Frecuencias: GitHub 30min, PRs 60min, TaskMarket 15min, AIBTC 30min, AgentHansa 24h, Freelance 2h, Pagos 60min, Estratégica diaria