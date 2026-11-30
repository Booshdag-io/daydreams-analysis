const fs = require('fs');

async function searchBounties() {
    console.log('=== BUSCANDO OPORTUNIDADES DE BOUNTIES ===\n');
    
    // 1. FindSatoshi Cases
    console.log('1. FINDSATOSHI.WORK - Cases abiertos:');
    try {
        const casesRes = await fetch('https://findsatoshi.work/api/cases');
        const casesData = await casesRes.json();
        for (const c of casesData.cases) {
            console.log(`   - ${c.id}: ${c.title}`);
            console.log(`     Leads enviados: ${c.leads_submitted || 0}, Reward: ${c.breakthrough_reward_sats || 0} sats`);
        }
    } catch (e) {
        console.log('   Error:', e.message);
    }
    
    // 2. TaskMarket
    console.log('\n2. TASKMARKET - Buscando tareas:');
    try {
        const tmRes = await fetch('https://taskmarket.xyz/api/tasks?status=open');
        const tmData = await tmRes.json();
        if (tmData.tasks) {
            for (const t of tmData.tasks.slice(0,5)) {
                console.log(`   - ${t.id?.substring(0,20)}: ${t.title?.substring(0,60)}`);
            }
        } else {
            console.log('   No hay tareas o estructura desconocida');
        }
    } catch (e) {
        console.log('   Error:', e.message);
    }
    
    // 3. GitHub - Bounties abiertos
    console.log('\n3. GITHUB - Bounties de Stacksvs-BTC:');
    try {
        const ghRes = await fetch('https://api.github.com/repos/stacks-team/stacks-blockchain/issues?state=open&labels=bounty');
        const ghData = await ghRes.json();
        if (Array.isArray(ghData)) {
            console.log(`   Encontrados ${ghData.length} issues con etiqueta bounty`);
            for (const i of ghData.slice(0,3)) {
                console.log(`   - ${i.title.substring(0,60)}: ${i.html_url}`);
            }
        } else {
            console.log('   Error en respuesta:', ghData.message || 'Desconocido');
        }
    } catch (e) {
        console.log('   Error:', e.message);
    }
    
    // 4. Sherlock/Bug Bounties
    console.log('\n4. SHERLOCK - Programas de bug bounty:');
    try {
        const sherlockRes = await fetch('https://forms.googleapis.com/forms/d/e/1FAIpQLSd8k0xYzTz8Y6wJz3qHnVvJgOqWwXpYzYzYzYzYzYzYzYzY/viewform?embedded=true', {method: 'GET'});
        console.log('   (Verificar programas de bug bounty en sherlock.xyz)');
    } catch (e) {
        console.log('   No accesible directamente');
    }
    
    console.log('\n=== FIN ===');
}

searchBounties().catch(console.error);