const https = require('https');
const http = require('http');

function fetchJson(url) {
    return new Promise((resolve, reject) => {
        const client = url.startsWith('https') ? https : http;
        client.get(url, (res) => {
            let data = '';
            res.on('data', chunk => data += chunk);
            res.on('end', () => {
                try {
                    resolve(JSON.parse(data));
                } catch (e) {
                    resolve(data);
                }
            });
        }).on('error', reject);
    });
}

async function main() {
    const catalogUrl = 'https://lumenhouse.xyz/catalog.json';
    const productUrl = 'https://lumenhouse.xyz/wares/agent-delivery-manifest-kit-v1/index.json';
    
    console.log('=== VERIFICACIÓN DE HECHO - Lumen House ===\n');
    
    // Producto a verificar
    const productName = "Agent Delivery Manifest Kit v1";
    
    // 1. Obtener catalog
    console.log('1. Cargando catalog.json...');
    const catalog = await fetchJson(catalogUrl);
    console.log(`   Catalog: ${catalog.name}`);
    console.log(`   Last checked: ${catalog.last_checked}`);
    
    // 2. Obtener datos del producto directamente
    console.log('\n2. Cargando index.json del producto...');
    const productData = await fetchJson(productUrl);
    console.log(`   Nombre: ${productData.name}`);
    console.log(`   Versión: ${productData.version}`);
    console.log(`   Precio USDC: ${productData.price.amount} ${productData.price.currency}`);
    console.log(`   Tamaño: ${productData.artifact.size_bytes} bytes`);
    console.log(`   SHA256: ${productData.artifact.sha256}`);
    console.log(`   Runtime: ${productData.requirements.runtime_source_compatibility}`);
    console.log(`   Licencia: ${productData.license.spdx_identifier}`);
    
    // 3. Buscar en catalog.json
    console.log('\n3. Buscando en catalog.json...');
    const offers = catalog.offers || [];
    let foundInCatalog = null;
    for (const offer of offers) {
        if (offer.id === 'agent-delivery-manifest-kit-v1' || 
            (offer.name && offer.name.toLowerCase().includes('manifest'))) {
            foundInCatalog = offer;
            console.log(`   Encontrado: ${offer.name || offer.id}`);
            break;
        }
    }
    
    if (!foundInCatalog) {
        console.log('   NO encontrado en catalog.json');
    }
    
    // 4. Verificar hecho específico: versión del runtime
    console.log('\n=== HECHO A VERIFICAR ===');
    console.log('Producto: Agent Delivery Manifest Kit v1');
    console.log('Hecho: Versión mínima requerida de Node.js');
    
    const catalogRuntime = foundInCatalog ? foundInCatalog.requirements?.runtime_source_compatibility : 'NO DISPONIBLE EN CATALOG';
    const publicRuntime = productData.requirements.runtime_source_compatibility;
    
    console.log(`\nValor en catalog.json: ${catalogRuntime}`);
    console.log(`Valor en pagina publica (${productUrl}): ${publicRuntime}`);
    
    const conclusion = catalogRuntime !== publicRuntime ? 'one_source_omits_the_fact' : 'agree';
    
    console.log(`\nCONCLUSION: ${conclusion === 'agree' ? 'Los valores coinciden' : 'One source omits the fact'}`);
    
    // Resultado
    const result = {
        product_name: productName,
        fact_checked: "Node.js runtime requirement",
        catalog_url: catalogUrl,
        public_url: productUrl,
        catalog_value: catalogRuntime,
        public_page_value: publicRuntime,
        conclusion: conclusion,
        timestamp: new Date().toISOString()
    };
    
    console.log('\n=== JSON RESULTADO ===');
    console.log(JSON.stringify(result, null, 2));
}

main().catch(console.error);