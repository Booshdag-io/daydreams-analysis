# Graph Report - Open Code $$  (2026-11-28)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 50 nodes · 95 edges · 11 communities (1 shown, 10 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OportunidadIngreso
- modo_no_interactivo
- GestorOportunidades
- menu_principal
- search_agent.py

## God Nodes (most connected - your core abstractions)
1. `GestorOportunidades` - 12 edges
2. `OportunidadIngreso` - 11 edges
3. `menu_principal()` - 10 edges
4. `modo_no_interactivo()` - 8 edges
5. `main()` - 6 edges
6. `crear_oportunidades_iniciales()` - 5 edges
7. `search_bing()` - 3 edges
8. `Clase para representar una oportunidad de ingreso.` - 1 edges
9. `Programa para registrar oportunidades de ingresos en un archivo JSON. Permite…` - 1 edges
10. `Crea las oportunidades iniciales basadas en la investigación.` - 1 edges

## Surprising Connections (you probably didn't know these)
- `crear_oportunidades_iniciales()` --calls--> `OportunidadIngreso`  [EXTRACTED]
  registrar_oportunidades.py → registrar_oportunidades.py  _Bridges community 1 → community 3_
- `menu_principal()` --calls--> `OportunidadIngreso`  [EXTRACTED]
  registrar_oportunidades.py → registrar_oportunidades.py  _Bridges community 1 → community 6_
- `main()` --calls--> `GestorOportunidades`  [EXTRACTED]
  registrar_oportunidades.py → registrar_oportunidades.py  _Bridges community 4 → community 3_
- `menu_principal()` --calls--> `GestorOportunidades`  [EXTRACTED]
  registrar_oportunidades.py → registrar_oportunidades.py  _Bridges community 4 → community 6_
- `search_bing()` --calls--> `re`  [EXTRACTED]
  search_agent.py →   _Bridges community 10 → community 0_

## Import Cycles
- None detected.

## Communities (11 total, 10 thin omitted)

### Community 3 - "modo_no_interactivo"
Cohesion: 0.50
Nodes (3): crear_oportunidades_iniciales(), main(), modo_no_interactivo()

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `OportunidadIngreso` connect `OportunidadIngreso` to `registrar_oportunidades.py`, `modo_no_interactivo`, `.agregar`, `menu_principal`, `.listar`, `.mostrar`?**
  _High betweenness centrality (0.236) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `menu_principal()` (e.g. with `.agregar()` and `.buscar()`) actually correct?**
  _`menu_principal()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Why does `GestorOportunidades` connect `GestorOportunidades` to `registrar_oportunidades.py`, `modo_no_interactivo`, `.agregar`, `menu_principal`, `.listar`, `.mostrar`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Why does `menu_principal()` connect `menu_principal` to `OportunidadIngreso`, `registrar_oportunidades.py`, `modo_no_interactivo`, `GestorOportunidades`, `.agregar`, `.listar`, `.mostrar`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._