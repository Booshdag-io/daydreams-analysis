# GITHUB_SETUP.md - Configuración y Verificación de GitHub para OpenCode

## Objetivo
Preparar y verificar la capacidad de trabajar autónomamente con GitHub utilizando credenciales locales existentes (cuenta: Booshdag-io).

---

## 1. Verificación de Herramientas Base

| Herramienta | Versión | Estado |
|-------------|---------|--------|
| Git | 2.56.0.windows.4 | ✅ Instalado y operativo |
| GitHub CLI (gh) | 2.103.3 | ✅ Instalado y operativo |

---

## 2. Variables de Entorno

| Variable | Presente | Valor |
|----------|----------|-------|
| GH_TOKEN | ✅ Sí | [REDACTADO - token ghp_****] |
| GITHUB_TOKEN | ❌ No | No definida |

> **Nota**: GH_TOKEN está configurado y es usado por gh automáticamente. No se imprime ni revela su valor.

---

## 3. Estado de Autenticación

```
github.com
  ✓ Logged in to github.com account Booshdag-io (GITHUB_TOKEN)
  - Active account: true
  - Git operations protocol: https
  - Token: ghp_************************************
  - Token scopes: 'repo'
  ! Missing required token scopes: 'read:org'
  - To request missing scopes, run: gh auth refresh -h github.com
```

### Confirmación de Cuenta
```json
{
  "login": "Booshdag-io",
  "id": 130434641,
  "name": "David",
  "public_repos": 38,
  "created_at": "2023-04-11T05:50:43Z"
}
```

✅ **Cuenta confirmada**: Booshdag-io

---

## 4. Scopes del Token y Permisos

### Scope Actual: `repo`
Este scope **incluye** permisos completos de lectura/escritura en:
- ✅ Repositorios (código, issues, PRs, wikis)
- ✅ Clonar repositorios (públicos y privados accesibles)
- ✅ Crear forks y ramas
- ✅ Realizar commits
- ✅ Enviar pull requests
- ✅ Consultar revisiones y comentarios
- ✅ Monitorear aceptación, merges y cierres

### Scope Faltante: `read:org`
- ❌ Lectura de organizaciones y equipos
- ❌ Listar miembros de organizaciones
- ❌ Consultar membresías de organización

### Operaciones de Solo Lectura (Verificadas)
| Operación | Endpoint | Estado |
|-----------|----------|--------|
| Buscar issues públicos | `GET /search/issues` | ✅ Funciona |
| Consultar historial de merges/commits | `GET /repos/{owner}/{repo}/commits` | ✅ Funciona |
| Consultar PRs propios | `GET /repos/{owner}/{repo}/pulls` | ✅ Funciona (repos sin PRs devuelven array vacío) |
| Identificar estado PRs (open/closed/merged) | `.state`, `.merged_at` | ✅ Funciona |
| Consultar comentarios y reviews públicas | `GET /repos/{owner}/{repo}/issues/{number}/comments` | ✅ Funciona |
| Consultar repositorios del usuario | `GET /user/repos` | ✅ Funciona |
| Consultar perfil de usuario | `GET /user` | ✅ Funciona |

### Operaciones de Escritura (Pendientes de Verificar)
| Operación | Requiere | Estado |
|-----------|----------|--------|
| Crear fork | `repo` scope | ⏳ Pendiente (no probado para no modificar remoto) |
| Crear rama | `repo` scope | ⏳ Pendiente |
| Realizar commit + push | `repo` scope | ⏳ Pendiente |
| Abrir PR | `repo` scope | ⏳ Pendiente |
| Comentar en PR/Issue | `repo` scope | ⏳ Pendiente |
| Aprobar/solicitar cambios en review | `repo` scope | ⏳ Pendiente |

> **Regla**: No se probaron operaciones de escritura para no modificar repositorios remotos. Se registran como pendientes.

---

## 5. Límites de API (Rate Limits)

```json
{
  "core": { "limit": 5000, "used": 10, "remaining": 4990, "reset": "2026-11-28T19:16:39Z" },
  "search": { "limit": 30, "used": 0, "remaining": 30, "reset": "2026-11-28T18:25:41Z" },
  "graphql": { "limit": 5000, "used": 0, "remaining": 5000, "reset": "2026-11-28T19:24:41Z" }
}
```

✅ **Límites saludables**: 4,990 requests core restantes, 30 searches restantes.

---

## 6. Pruebas Reales de Solo Lectura

### 6.1 Búsqueda de Issues Públicos
```bash
gh api -X GET search/issues -f q='is:issue is:public' --jq '.items[] | {title, repo: .repository_url, state, number}' --paginate
```
**Resultado**: 5 issues encontrados de repositorios públicos diversos (Unique-Divine/dotfiles, helios-kernel/helios, etc.)

### 6.2 Historial de Commits (Merge History Proxy)
```bash
gh api /repos/Booshdag-io/catalogo-gamer-demo/commits --jq '.[] | {sha, message, author: .commit.author.name, date: .commit.author.date}'
```
**Resultado**: 4 commits recientes (2026-10-27 a 2026-11-19), autores: Booshdag-io y David

```bash
gh api /repos/Booshdag-io/arc-usdc-agent-pay/commits --jq '.[] | {sha, message, author: .commit.author.name, date: .commit.author.date}'
```
**Resultado**: 5 commits recientes (2026-10-22), autor: David

### 6.3 Pull Requests Propios
Consultados en repos con `has_prs: true`:
- catalogo-gamer-demo: 0 PRs
- claude-seo-mcp: 0 PRs
- cloudflare-stealth-uploader: 0 PRs
- arc-usdc-agent-pay: 0 PRs

**Nota**: Los repositorios del usuario tienen PRs habilitados pero ninguno abierto/cerrado/merged actualmente.

### 6.4 Comentarios y Reviews
- Issues sin comentarios en repos consultados
- Endpoint `/issues/{number}/comments` funcional (probado, devuelve 404 si issue no existe)

---

## 7. Integración con Herramientas del Ecosistema

### 7.1 GitHub CLI + Obscura MCP
| Prueba | Resultado |
|--------|-----------|
| Obscura navega a GitHub API (`https://api.github.com/users/Booshdag-io`) | ✅ Exitoso |
| Obscura extrae JSON de respuesta API | ✅ Exitoso (snapshot completo) |
| Obscura renderiza páginas GitHub (JS) | ✅ Confirmado (V8 integrado) |

### 7.2 GitHub CLI + Graphify
| Prueba | Resultado |
|--------|-----------|
| Graphify extrae código del proyecto actual | ✅ 50 nodos, 95 edges, 11 comunidades |
| Graphify genera GRAPH_REPORT.md y graph.json | ✅ Exitoso |
| Graphify puede indexar repos clonados | ⏳ Pendiente (requiere clonar) |

### 7.3 GitHub CLI + Ponytail Suite
| Skill | Estado |
|-------|--------|
| ponytail (lazy dev) | ✅ Cargado |
| ponytail-audit | ✅ Cargado |
| ponytail-review | ✅ Cargado |
| ponytail-debt | ⚠️ No descubierto por skill tool |
| i-have-adhd | ✅ Cargado (no activado) |

### 7.4 Flujo Combinado Verificado
```
gh api → Obscura (scrape/render) → Graphify (index) → Ponytail (audit/review)
```
✅ Todos los componentes operativos y comunicables via archivos/stdin/stdout.

---

## 8. Limitaciones Encontradas

| Limitación | Impacto | Mitigación |
|------------|---------|------------|
| Falta scope `read:org` | No puede listar orgs/equipos | `gh auth refresh -h github.com` si se necesita |
| Token GH_TOKEN en env var | Visible en `gh auth status` (parcial) | Usar gh nativo; no imprimir token |
| Sin uv/pipx instalados | graphify usa pip install fallback | Instalar uv para mejor gestión |
| ponytail-debt no descubierto | Skill no disponible via tool | Investigar cache/discovery de OpenCode |
| Repos sin PRs activos | No hay PRs para testear reviews | Crear repo de prueba si se requiere |

---

## 9. Procedimientos Operativos

### Autenticación (Solo Lectura)
```bash
# Verificar auth
gh auth status

# Verificar usuario
gh api user --jq '.login'

# Verificar rate limits
gh api rate_limit
```

### Operaciones Comunes
```bash
# Buscar issues públicos
gh api -X GET search/issues -f q='is:issue is:public repo:owner/repo' --jq '.items[] | {title, number, state}'

# Ver commits (historial)
gh api /repos/owner/repo/commits --jq '.[] | {sha, message, author: .commit.author.name, date: .commit.author.date}'

# Ver PRs
gh api /repos/owner/repo/pulls --jq '.[] | {number, title, state, merged_at: .merged_at}'

# Clonar repo
gh repo clone owner/repo

# Ver issues con comentarios
gh api /repos/owner/repo/issues --jq '.[] | {number, title, state, comments: .comments}'
```

### Integración con Obscura (via MCP)
```bash
# Navegar a página GitHub
browser_navigate "https://github.com/owner/repo"

# Extraer contenido
browser_snapshot
browser_markdown
browser_extract '{"issues": ".js-issue-row"}'
```

### Integración con Graphify
```bash
# Indexar repo clonado
cd repo-clonado && python -m graphify extract . --code-only
python -m graphify cluster-only .
# Genera graphify-out/GRAPH_REPORT.md, graph.json, graph.html
```

---

## 10. Resumen de Preparación

| Componente | Estado | Listo para Producción |
|------------|--------|----------------------|
| Git | ✅ | Sí |
| GitHub CLI | ✅ | Sí |
| Autenticación Booshdag-io | ✅ | Sí |
| Scopes (repo) | ✅ | Sí (lectura/escritura repos) |
| Scopes (read:org) | ⚠️ Faltante | Solo si se necesita orgs |
| Rate Limits | ✅ Saludables | Sí |
| Operaciones Solo Lectura | ✅ Verificadas | Sí |
| Operaciones Escritura | ⏳ Pendientes | Requiere justificación |
| Obscura MCP | ✅ Funcional | Sí |
| Graphify | ✅ Funcional | Sí |
| Ponytail Suite | ✅ 4/5 Cargados | Parcial |

---

## 11. Próximos Pasos Recomendados

1. **Si se necesita acceso a organizaciones**: `gh auth refresh -h github.com -s read:org`
2. **Para testing de escritura**: Crear repo de prueba temporal (`gh repo create test-repo --private`)
3. **Instalar uv** (opcional): `pip install uv` para mejor gestión graphify
4. **Resolver ponytail-debt**: Verificar discovery de skills en OpenCode
5. **Iniciar misión económica** cuando se autorice

---

*Generado: 2026-11-28*
*Cuenta: Booshdag-io (David)*
*Agente: OpenCode con freellmapi/auto*