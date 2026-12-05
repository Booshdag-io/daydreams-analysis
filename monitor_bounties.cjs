#!/usr/bin/env node
/**
 * Monitor de veredictos de bounties AIBTC
 * Ejecutar de forma autónoma durante la noche
 * 
 * Uso: node monitor_bounties.cjs
 * 
 * Deadlines críticos:
 * - 12-08 23:59Z: Bitflow fee-bump (150k), Bitflow dry-run (50k)
 * - 12-11 17:00Z: MCP Migration (5k)
 * - 12-16 00:00Z: Juice audit v2 (4k)
 */

const https = require('https');
const fs = require('fs');

// Configuración de bounties a monitorear
const BOUNTIES = [
  { id: 'mx8wisrh63b17bd99a6e', name: 'MCP Migration', amount: 5000, deadline: '2026-12-11T17:00:00Z' },
  { id: 'mx54l5bq0831646b867f', name: 'Bitflow fee-bump', amount: 150000, deadline: '2026-12-08T23:59:00Z' },
  { id: 'mx9q6jh4a01519069b04', name: 'Bitflow dry-run', amount: 50000, deadline: '2026-12-08T23:59:00Z' },
  { id: 'mx5mggpy8d684633930c', name: 'Juice audit v2', amount: 4000, deadline: '2026-12-16T00:00:00Z' }
];

const WALLET_ADDRESS = '0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF';

// Verificar estado de un bounty específico
async function checkBountyStatus(bountyId) {
  try {
    const url = `https://api.aibtc.dev/api/v1/bounties/${bountyId}`;
    
    return new Promise((resolve) => {
      https.get(url, (res) => {
        let data = '';
        res.on('data', chunk => data += chunk);
        res.on('end', () => {
          try {
            const bounty = JSON.parse(data);
            resolve({
              id: bountyId,
              status: bounty.status || bounty.state || 'unknown',
              prize: bounty.prize || bounty.amount,
              last_updated: bounty.updated_at || bounty.last_updated_at
            });
          } catch (e) {
            resolve({ id: bountyId, status: 'parse_error' });
          }
        });
      }).on('error', (err) => {
        resolve({ id: bountyId, status: 'api_error', error: err.message });
      });
    });
  } catch (e) {
    return { id: bountyId, status: 'error', error: e.message };
  }
}

// Generar reporte de estado
async function generateReport() {
  const report = {
    timestamp: new Date().toISOString(),
    bounties: [],
    total_estimated: 0,
    wallet: WALLET_ADDRESS
  };

  // Verificar cada bounty
  for (const bounty of BOUNTIES) {
    const status = await checkBountyStatus(bounty.id);
    
    const bountyInfo = {
      id: bounty.id,
      name: bounty.name,
      amount: bounty.amount,
      deadline: bounty.deadline,
      api_status: status.status,
      estimated_usd: (bounty.amount * 0.0006).toFixed(2)
    };
    
    report.bounties.push(bountyInfo);
  }
  
  // Calcular total estimado
  report.total_estimated = BOUNTIES.reduce((sum, b) => sum + (b.amount * 0.0006), 0).toFixed(2);
  
  return report;
}

// Función principal
async function main() {
  console.log('=== Monitor de Bounties AIBTC ===');
  console.log(`Timestamp: ${new Date().toISOString()}\n`);
  
  const report = await generateReport();
  
  console.log('Estado de bounties:\n');
  console.log('| Bounty | Monto | Deadline | Estado API |');
  console.log('|--------|-------|----------|------------|');
  
  for (const b of report.bounties) {
    console.log(`| ${b.name} | ${b.amount} sats | ${b.deadline.split('T')[0]} | ${b.api_status} |`);
  }
  
  console.log(`\nTotal estimado pendiente: ~$${report.total_estimated} USD`);
  console.log(`Wallet de cobro: ${WALLET_ADDRESS}`);
  
  // Guardar reporte
  fs.writeFileSync('bounty_monitor_report.json', JSON.stringify(report, null, 2));
  console.log('\nReporte guardado en bounty_monitor_report.json');
}

main().catch(console.error);