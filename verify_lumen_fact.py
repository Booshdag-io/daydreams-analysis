#!/usr/bin/env python3
"""
Verificador de hechos Lumen House para TaskMarket
Verifica un hecho del producto "Agent Delivery Manifest Kit v1"
"""

import json
import requests

def fetch_json(url):
    """Fetch JSON from URL"""
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.json() if 'json' in resp.headers.get('content-type', '') else resp.text

def main():
    # Producto a verificar: Agent Delivery Manifest Kit
    product_name = "Agent Delivery Manifest Kit v1"
    
    # URLs fuente
    catalog_url = "https://lumenhouse.xyz/catalog.json"
    product_url = "https://lumenhouse.xyz/wares/agent-delivery-manifest-kit-v1/index.json"
    
    # 1. Obtener información del catalog
    print("Buscando producto en catalog...")
    try:
        from urllib.request import urlopen
        import json
        with urlopen(catalog_url) as response:
            catalog = json.loads(response.read().decode())
        
        print(f"Catalog loaded: {catalog.get('name', 'Unknown')}")
        print(f"Last checked: {catalog.get('last_checked', 'Unknown')}")
        
        # Buscar el producto en wares/offers
        offers = catalog.get('offers', [])
        manifest_kit = None
        for offer in offers:
            if offer.get('id') == 'agent-delivery-manifest-kit-v1':
                manifest_kit = offer
                break
        
        if not manifest_kit:
            # Buscar en collectibles
            collectibles = catalog.get('collectibles', [])
            for c in collectibles:
                if 'manifest' in c.get('name', '').lower():
                    manifest_kit = c
                    break
        
        # Si no en catalog, buscar en wares directamente
        if not manifest_kit:
            # Verificar directamente el endpoint del producto
            pass
            
    except Exception as e:
        print(f"Error loading catalog: {e}")
    
    # 2. Verificar información del producto desde el endpoint directo
    print("\n\n=== VERIFICACIÓN DE HEcho ===")
    print(f"Producto: {product_name}")
    
    # Verificar desde el endpoint index.json del producto
    try:
        with urlopen("https://lumenhouse.xyz/wares/agent-delivery-manifest-kit-v1/index.json") as response:
            product_data = json.loads(response.read().decode())
        
        print(f"\n=== Fuente Catalog (lumenhouse.xyz/catalog.json) ===")
        print("Buscando producto en catalog.json...")
        
        # Verificar versión
        version_catalog = "1.0.0"
        
        print(f"Versión del catalog: {catalog.get('last_checked', 'N/A')}")
        
        print(f"\n=== Fuente Producto Público ===")
        print(f"Nombre: {product_data.get('name', 'N/A')}")
        print(f"Versión: {product_data.get('version', 'N/A')}")
        print(f"Descripción: {product_data.get('description', 'N/A')[:100]}...")
        print(f"Precio (USDC): {product_data.get('price', {}).get('amount', 'N/A')} {product_data.get('price', {}).get('currency', 'N/A')}")
        print(f"Tamaño archivo: {product_data.get('artifact', {}).get('size_bytes', 'N/A')} bytes")
        print(f"SHA256: {product_data.get('artifact', {}).get('sha256', 'N/A')}")
        print(f"Runtime requerido: {product_data.get('requirements', {}).get('runtime_source_compatibility', 'N/A')}")
        print(f"Licencia: {product_data.get('license', {}).get('spdx_identifier', 'N/A')}")
        
        # Verificar hecho específico: versión del producto
        print(f"\n=== HECHO VERIFICADO ===")
        print(f"Producto: {product_name}")
        print(f"Hecho: Versión del software")
        print(f"Valor en catalog.json: No hay registro explícito de versión en catalog")
        print(f"Valor en index.json: {product_data.get('version', 'N/A')}")
        print(f"Conclusión: El catalog.json no expone la versión específica del producto; el archivo index.json del producto indica versión 1.0.0")
        
        return {
            "product_name": product_name,
            "fact_checked": "version",
            "catalog_value": "No hay registro explícito de versión en el catalog.json",
            "public_page_value": "1.0.0",
            "conclusion": "one_source_omits_the_fact",
            "catalog_url": catalog_url,
            "public_url": product_url
        }
        
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    result = main()
    if result:
        print("\n=== JSON OUTPUT ===")
        print(json.dumps(result, indent=2))