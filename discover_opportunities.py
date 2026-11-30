#!/usr/bin/env python3
"""
Discover new income opportunities beyond known platforms.
Explores: agent markets, microservices, data processing, digital products, etc.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).parent
PENDIENTES_HUMANO_FILE = PROJECT_DIR / "PENDIENTES_HUMANO.md"

sys.path.insert(0, str(PROJECT_DIR))
from opportunity_store import store

def log_human_pending(task, details):
    entry = f"\n## {datetime.now(timezone.utc).isoformat()} - {task}\n{details}\n"
    try:
        with open(PENDIENTES_HUMANO_FILE, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception:
        pass

def check_agent_markets():
    """Explore agent-to-agent service markets"""
    opportunities = []
    
    # x402 protocol - pay-per-API-call
    opportunities.append({
        "id": "x402-agent-services",
        "canal": "Agent Markets (x402)",
        "titulo": "Servicios de microservicios para agentes via x402",
        "recompensa": "Por uso (pay-per-call)",
        "estado": "EXPLORATORIO",
        "detectado": datetime.now(timezone.utc).isoformat(),
        "fuente": "Protocolo x402 + AIBTC sponsor relay",
        "descripcion": "Crear microservicios que cobran por uso via x402 (HTTP 402 Payment Required). Ejemplos: conversión de archivos, análisis de código, procesamiento de datos, scraping, resumen de documentos.",
        "nuestras_herramientas": ["Python", "FFmpeg", "Obscura", "Graphify", "Ponytail"],
        "compatibilidad_ia": "ALTA - podemos construir y operar agentes",
        "dificultad": "MEDIA - requiere infraestructura + marketing",
        "verificaciones": {
            "demanda_real": "Por validar",
            "competencia": "Baja (mercado naciente)",
            "tecnologia_madura": "x402 en desarrollo activo",
            "cobro": "USDC/Base via x402 facilitator"
        },
        "proximos_pasos": [
            "Investigar x402 facilitator deployment",
            "Identificar casos de uso de alta demanda",
            "Construir MVP de 1-2 servicios",
            "Probar con agentes AIBTC"
        ]
    })
    
    # AgentHansa / similar
    log_human_pending(
        "Agent Markets: AgentHansa Exploration",
        "Investigar AgentHansa y mercados de agentes similares:\n"
        "- ¿Hay demanda real de servicios de agentes?\n"
        "- ¿Qué tipos de tareas pagan?\n"
        "- ¿Cómo se cobra? (x402, crypto, fiat)\n"
        "- ¿Requiere registro/identidad?\n\n"
        "Acción: Explorar agenthansa.xyz y documentar hallazgos"
    )
    opportunities.append({
        "id": "agenthansa-exploration",
        "canal": "Agent Markets",
        "titulo": "Explorar AgentHansa y mercados de agentes",
        "recompensa": "Desconocida",
        "estado": "PENDIENTE INVESTIGACIÓN",
        "detectado": datetime.now(timezone.utc).isoformat(),
        "fuente": "Conocimiento general",
        "notas": "Requiere exploración web con Obscura"
    })
    
    return opportunities

def check_data_services():
    """Data processing, cleaning, conversion services"""
    opportunities = []
    
    services = [
        {
            "id": "data-cleaning-service",
            "titulo": "Servicio de limpieza y normalización de datos (CSV/Excel/JSON)",
            "recompensa": "$10-500/proyecto",
            "skills": ["pandas", "openpyxl", "Python"],
            "demanda": "Alta - empresas necesitan datos limpios"
        },
        {
            "id": "file-conversion-service",
            "titulo": "Conversión de archivos masiva (PDF→txt, video→audio, imágenes→webp, etc.)",
            "recompensa": "$5-200/proyecto",
            "skills": ["FFmpeg", "Pillow", "pypdf", "Python"],
            "demanda": "Media-Alta - automatizable"
        },
        {
            "id": "web-scraping-service",
            "titulo": "Extracción de datos web estructurada (Obscura + Python)",
            "recompensa": "$20-1000/proyecto",
            "skills": ["Obscura", "Playwright", "BeautifulSoup", "Python"],
            "demanda": "Alta - lead gen, precios, contenido"
        },
        {
            "id": "code-analysis-service",
            "titulo": "Análisis de código y documentación técnica (Graphify + Ponytail)",
            "recompensa": "$50-2000/proyecto",
            "skills": ["Graphify", "Ponytail", "AST parsing", "Python"],
            "demanda": "Media - empresas tecnológicas"
        },
        {
            "id": "video-editing-automation",
            "titulo": "Edición de video automatizada (FFmpeg + Python)",
            "recompensa": "$20-500/video",
            "skills": ["FFmpeg", "Python", "moviepy"],
            "demanda": "Creadores contenido, marketing"
        }
    ]
    
    for svc in services:
        opportunities.append({
            **svc,
            "canal": "Microservicios/Datos",
            "estado": "VALIDAR DEMANDA",
            "detectado": datetime.now(timezone.utc).isoformat(),
            "fuente": "Análisis de skills disponibles",
            "compatibilidad_ia": "ALTA - totalmente automatizable",
            "dificultad": "BAJA-MEDIA",
            "verificaciones": {
                "demanda_real": "Por validar en plataformas freelance",
                "competencia": "Media",
                "cobro": "PayPal/crypto/fiat",
                "escalable": "Sí - puede convertirse en SaaS"
            }
        })
    
    return opportunities

def check_digital_products():
    """Digital products: templates, scripts, datasets, models"""
    opportunities = []
    
    products = [
        {
            "id": "python-automation-templates",
            "titulo": "Plantillas de automatización Python (scraping, bots, data processing)",
            "tipo": "Código/Plantillas",
            "precio_estimado": "$10-50 c/u",
            "plataforma": "Gumroad, GitHub Sponsors, propio"
        },
        {
            "id": "ffmpeg-presets-scripts",
            "titulo": "Presets y scripts FFmpeg para casos comunes (redes sociales, compresión, conversión)",
            "tipo": "Scripts/Config",
            "precio_estimado": "$5-30 c/u",
            "plataforma": "Gumroad, marketplace"
        },
        {
            "id": "graphify-knowledge-templates",
            "titulo": "Plantillas de análisis de código con Graphify",
            "tipo": "Metodología/Plantillas",
            "precio_estimado": "$20-100",
            "plataforma": "Propio, Notion, Gumroad"
        }
    ]
    
    for prod in products:
        opportunities.append({
            **prod,
            "canal": "Productos Digitales",
            "estado": "EXPLORATORIO",
            "detectado": datetime.now(timezone.utc).isoformat(),
            "fuente": "Análisis de assets propios",
            "compatibilidad_ia": "ALTA - creación asistida por IA",
            "dificultad": "BAJA (crear) - MEDIA (marketing/ventas)",
            "verificaciones": {
                "demanda": "Por validar",
                "competencia": "Media",
                "esfuerzo_inicial": "Bajo-Medio",
                "ingresos_pasivos": "Posible",
                "cobro": "Stripe/PayPal/crypto"
            }
        })
    
    return opportunities

def check_bug_bounty_alternatives():
    """Alternative bug bounty / security platforms"""
    log_human_pending(
        "Bug Bounties: Alternative Platforms Research",
        "Investigar plataformas alternativas sin depósito:\n"
        "- HackerOne (algunos programas sin depósito)\n"
        "- Bugcrowd\n"
        "- Intigriti\n"
        "- YesWeHack\n"
        "- Open Bug Bounty\n"
        "- Programas privados de empresas (GitHub Security Advisories, etc.)\n\n"
        "Criterio: Sin entry fee, sin staking, pagos verificados\n"
        "Acción: Explorar cada plataforma, filtrar por 'no deposit required'"
    )
    return [{
        "id": "bug-bounty-alternatives",
        "canal": "Bug Bounties (Alternativas)",
        "titulo": "Investigar plataformas bug bounty sin depósito",
        "recompensa": "Variable ($100-100k+)",
        "estado": "PENDIENTE INVESTIGACIÓN HUMANA",
        "detectado": datetime.now(timezone.utc).isoformat(),
        "fuente": "Conocimiento general",
        "notas": "Requiere investigación manual en múltiples plataformas"
    }]

def main():
    print(f"Opportunity Discovery - {datetime.now().isoformat()}")
    
    all_new = []
    all_new.extend(check_agent_markets())
    all_new.extend(check_data_services())
    all_new.extend(check_digital_products())
    all_new.extend(check_bug_bounty_alternatives())
    
    added = 0
    for opp in all_new:
        if store.add(opp):
            added += 1
            print(f"  NEW: {opp['id']} - {opp['titulo'][:60]}")
        else:
            print(f"  SKIP (duplicate): {opp['id']}")
    
    print(f"Discovery completed. Added {added} new opportunities. Total: {store.count()}")
    return 0

if __name__ == "__main__":
    from pathlib import Path
    sys.exit(main())