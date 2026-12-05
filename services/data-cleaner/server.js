#!/usr/bin/env node
/**
 * Server entry point for data-cleaner x402
 * 
 * USAGE:
 *   PORT=3002 HOST=0.0.0.0 node server.js
 * 
 * Then tunnel with cloudflared or ngrok for public access
 */

import { 
  cleanData,
  createServer, 
  X402_PRICE_SATS, 
  X402_PRICE_USDC, 
  WALLET_ADDRESS,
  verifyX402Payment,
  generatePaymentRequest 
} from './index.js';

const port = parseInt(process.env.PORT || '3002', 10);
const host = process.env.HOST || '0.0.0.0';

console.error(`Starting x402-enabled data cleaner server on ${host}:${port}`);
console.error(`Payment: $${X402_PRICE_USDC} USD ≈ ${X402_PRICE_SATS} sats to ${WALLET_ADDRESS}`);

createServer(port, host);