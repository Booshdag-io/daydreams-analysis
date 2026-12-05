#!/usr/bin/env node
/**
 * Data Cleaner Prototype
 * Deterministic cleaning before using AI models (only for ambiguity resolution)
 * 
 * SECURITY: Never processes wallet data, keys, mnemonics, or sensitive financial info
 * 
 * USAGE:
 *   echo '{"input": "..."}' | node index.js
 *   curl -X POST http://localhost:3001/clean -d '{"input": "..."}'
 *   
 * x402 PAYMENT USAGE:
 *   # Without payment - returns 402:
 *   curl -X POST http://localhost:3001/clean -d '{"input": "..."}'
 *   
 *   # With payment (requires x402 payment token):
 *   curl -X POST -H "Authorization: Bearer <x402_token>" http://localhost:3001/clean -d '{"input": "..."}'
 * 
 * To run publicly with x402 payments:
 *   WALLET_PRIVATE_KEY=0x... PORT=3002 node index.js
 *   Then tunnel with cloudflared or ngrok
 */

import http from 'node:http';
import crypto from 'node:crypto';

// x402 Configuration
const X402_PRICE_SATS = 1700; // ~0.01 USD at $40k BTC
const X402_PRICE_USDC = 0.01; // $0.01 USD
const WALLET_ADDRESS = '0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF'; // MetaMask Main (Base/EVM)

// Simple in-memory rate limiter
const rateLimitStore = new Map();
const RATE_LIMIT_WINDOW = 60000; // 1 minute
const RATE_LIMIT_MAX = 10; // 10 requests per minute

function checkRateLimit(clientIp) {
  const now = Date.now();
  const windowStart = now - RATE_LIMIT_WINDOW;
  
  if (!rateLimitStore.has(clientIp)) {
    rateLimitStore.set(clientIp, []);
  }
  
  const requests = rateLimitStore.get(clientIp).filter(time => time > windowStart);
  
  if (requests.length >= RATE_LIMIT_MAX) {
    return false;
  }
  
  requests.push(now);
  rateLimitStore.set(clientIp, requests);
  return true;
}

// x402 Payment verification (simplified for demonstration)
// In production, use a proper x402 library to verify JWT/Payment tokens
async function verifyX402Payment(authorizationHeader) {
  if (!authorizationHeader) return { valid: false, reason: 'Missing Authorization header' };
  
  // Parse Bearer token
  const parts = authorizationHeader.split(' ');
  if (parts.length !== 2 || parts[0] !== 'Bearer') {
    return { valid: false, reason: 'Invalid Authorization format' };
  }
  
  const token = parts[1];
  
  // Simple token validation - in production, use proper x402 verification
  // This is a placeholder that validates a test token format
  try {
    const tokenData = JSON.parse(Buffer.from(token.split('.')[1], 'base64').toString());
    
    // Check if token is for this service and valid
    if (tokenData.aud !== 'data-cleaner' && tokenData.service !== 'data-cleaner') {
      return { valid: false, reason: 'Token not for this service' };
    }
    
    if (tokenData.exp && Date.now() > tokenData.exp * 1000) {
      return { valid: false, reason: 'Token expired' };
    }
    
    // Verify payment amount (simplified)
    if (tokenData.amount && tokenData.amount < X402_PRICE_USDC) {
      return { valid: false, reason: 'Insufficient payment' };
    }
    
    return { valid: true };
  } catch (e) {
    return { valid: false, reason: 'Invalid token format' };
  }
}

// Generate a payment request (for testing purposes)
function generatePaymentRequest() {
  return {
    expected_payment: {
      amount: X402_PRICE_USDC.toString(),
      asset: 'usdc',
      destination: WALLET_ADDRESS
    }
  };
}

// Deterministic rules - pure functions, no external API calls needed for these
const CLEANING_RULES = {
  trim: (s) => typeof s === 'string' ? s.trim() : s,
  deduplicate: (arr) => Array.isArray(arr) ? [...new Set(arr)] : arr,
  lowercase_keys: (obj) => typeof obj === 'object' && obj !== null && !Array.isArray(obj) 
    ? Object.fromEntries(Object.entries(obj).map(([k, v]) => [k.toLowerCase(), v]))
    : obj,
  schema_fields: (obj, fields) => typeof obj === 'object' && obj !== null && !Array.isArray(obj)
    ? Object.fromEntries(Object.entries(obj).filter(([k]) => fields.includes(k)))
    : obj,
  max_items: (arr, max) => Array.isArray(arr) ? arr.slice(0, max) : arr
};

// Regex patterns for common cleaning tasks
const PATTERNS = {
  // Remove control characters except newline/tab
  controlChars: /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g,
  // Multiple spaces to single
  extraSpaces: /\s{2,}/g,
  // Multiple newlines to single
  extraNewlines: /\n{3,}/g,
  // Email-like tokens (normalize but keep structure)
  email: /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g,
  // Phone numbers - normalize format
  phone: /\+?1?[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}/g
};

// Simple validators
const VALIDATORS = {
  isJson: (str) => {
    try { JSON.parse(str); return true; } catch { return false; }
  },
  isNonEmptyString: (s) => typeof s === 'string' && s.trim().length > 0,
  isNumericId: (s) => typeof s === 'string' && /^\d+$/.test(s.trim())
};

// Deterministic cleaner - no AI needed
function cleanText(text) {
  if (typeof text !== 'string') return { cleaned: text, warnings: ['Input is not a string'] };
  
  let cleaned = text;
  const warnings = [];
  
  // Remove control chars
  cleaned = cleaned.replace(PATTERNS.controlChars, '');
  
  // Normalize whitespace
  cleaned = cleaned.replace(PATTERNS.extraSpaces, ' ');
  cleaned = cleaned.replace(PATTERNS.extraNewlines, '\n\n');
  
  // Trim
  cleaned = CLEANING_RULES.trim(cleaned);
  
  // Check for potential sensitive data markers (warn only, don't process)
  if (/mnemonic|seed phrase|private key/i.test(cleaned)) {
    warnings.push('Input contains potential sensitive wallet data - passing through without modification');
  }
  
  return { cleaned, warnings };
}

// Clean array records deterministically
function cleanRecords(records, rules = {}) {
  const stats = {
    total: Array.isArray(records) ? records.length : 1,
    cleaned: 0,
    filtered: 0,
    warnings: []
  };
  
  if (!Array.isArray(records)) records = [records];
  
  let cleaned = records.map((record, idx) => {
    if (typeof record !== 'object' || record === null) {
      stats.warnings.push(`Record ${idx}: not an object`);
      return null;
    }
    
    let cleanedRecord = { ...record };
    
    // Apply rules
    if (rules.trim && typeof cleanedRecord === 'object') {
      for (const [k, v] of Object.entries(cleanedRecord)) {
        if (typeof v === 'string') cleanedRecord[k] = CLEANING_RULES.trim(v);
      }
    }
    
    if (rules.lowercase_keys) {
      cleanedRecord = CLEANING_RULES.lowercase_keys(cleanedRecord);
    }
    
    if (rules.schema_fields && Array.isArray(rules.schema_fields)) {
      cleanedRecord = CLEANING_RULES.schema_fields(cleanedRecord, rules.schema_fields);
    }
    
    // Deduplicate within record values
    if (rules.deduplicate && typeof cleanedRecord === 'object') {
      for (const [k, v] of Object.entries(cleanedRecord)) {
        if (Array.isArray(v)) {
          cleanedRecord[k] = CLEANING_RULES.deduplicate(v);
        }
      }
    }
    
    stats.cleaned++;
    return cleanedRecord;
  }).filter(r => r !== null);
  
  if (rules.deduplicate && Array.isArray(cleaned)) {
    const seen = new Set();
    const initialLength = cleaned.length;
    cleaned = cleaned.filter(rec => {
      const key = JSON.stringify(rec);
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
    stats.filtered += (initialLength - cleaned.length);
  }

  if (rules.max_items && Array.isArray(cleaned)) {
    stats.filtered += Math.max(0, cleaned.length - rules.max_items);
    cleaned = CLEANING_RULES.max_items(cleaned, rules.max_items);
  }
  
  return { cleaned, stats, warnings: stats.warnings };
}

// Hook for future AI-assisted ambiguity resolution (zero external calls / zero spend now)
// Will be invoked only when deterministic rules detect ambiguous records requiring semantic judgment
async function resolveAmbiguityWithAI(record, ambiguityReason) {
  // AI ambiguity resolution hook - placeholder for future non-deterministic edge cases.
  // Currently passes through deterministically without making network requests or spending tokens.
  return { record, resolved: false, reason: ambiguityReason };
}

// Main clean function - deterministic first, AI only for ambiguity
function cleanData(input, options = {}) {
  const warnings = [];
  const stats = { processed: 0, rulesApplied: [] };
  
  if (!input || typeof input !== 'object') {
    return {
      cleaned: input,
      stats: { processed: 0, error: 'Invalid input' },
      warnings: ['Input must be a JSON object']
    };
  }
  
  stats.processed = 1;
  
  // Handle raw_text
  if (input.raw_text !== undefined) {
    const textResult = cleanText(input.raw_text);
    stats.rulesApplied.push('trim', 'control_chars', 'whitespace_normalize');
    return {
      cleaned: { raw_text: textResult.cleaned },
      stats,
      warnings: [...warnings, ...textResult.warnings]
    };
  }
  
  // Handle records array
  if (input.records !== undefined) {
    const rules = {
      trim: options.trim !== false,
      deduplicate: options.deduplicate === true,
      lowercase_keys: options.lowercase_keys === true,
      schema_fields: options.schema_fields,
      max_items: options.max_items
    };
    
    Object.entries(rules).forEach(([k, v]) => {
      if (v !== false && v !== undefined) stats.rulesApplied.push(k);
    });
    
    return cleanRecords(input.records, rules);
  }
  
  // Unknown format - pass through with warning
  warnings.push('Unknown input format - passing through without modification');
  return {
    cleaned: input,
    stats,
    warnings
  };
}

// HTTP server with x402 payment support
function createServer(port = 3001, host = '0.0.0.0') {
  const server = http.createServer((req, res) => {
    // CORS headers for public access
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
    
    // Handle OPTIONS preflight
    if (req.method === 'OPTIONS') {
      res.writeHead(204);
      res.end();
      return;
    }
    
    // Only accept POST
    if (req.method !== 'POST') {
      res.writeHead(405, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'Method not allowed' }));
      return;
    }
    
    // Get client IP for rate limiting
    const clientIp = req.headers['x-forwarded-for']?.split(',')[0]?.trim() || 
                     req.connection.remoteAddress || 
                     'unknown';
    
    // Rate limiting check
    if (!checkRateLimit(clientIp)) {
      res.writeHead(429, { 'Content-Type': 'application/json', 'Retry-After': '60' });
      res.end(JSON.stringify({ 
        error: 'Rate limit exceeded', 
        message: `Maximum ${RATE_LIMIT_MAX} requests per ${RATE_LIMIT_WINDOW/1000} seconds`,
        retry_after: 60 
      }));
      return;
    }
    
    let body = '';
    const maxSize = 1024 * 1024; // 1MB max payload
    let bodySize = 0;
    
    req.on('data', chunk => {
      bodySize += chunk.length;
      if (bodySize > maxSize) {
        // Abort the request - payload too large
        req.destroy();
        body = ''; // Clear to free memory
      }
      body += chunk;
    });
    
    req.on('end', async () => {
      // Check payload size
      if (bodySize > maxSize) {
        res.writeHead(413, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'Payload too large. Maximum size is 1MB.' }));
        return;
      }
      
      // x402 Payment verification
      const authorization = req.headers['authorization'];
      const paymentVerification = await verifyX402Payment(authorization);
      
      if (!paymentVerification.valid) {
        // Return 402 Payment Required with payment info
        res.writeHead(402, { 
          'Content-Type': 'application/json',
          'WWW-Authenticate': 'Bearer realm="data-cleaner", error="payment_required", error_description="x402 payment required"'
        });
        res.end(JSON.stringify({
          error: 'Payment Required',
          message: 'x402 payment needed to access this service',
          payment: generatePaymentRequest()
        }));
        return;
      }
      
      try {
        const bodyObj = JSON.parse(body);
        const inputData = bodyObj.input !== undefined ? bodyObj.input : bodyObj;
        // Extract options: from bodyObj.options, or from inputData.options, or direct params
        const options = bodyObj.options || (bodyObj.input && bodyObj.input.options) || (inputData && inputData.options) || {};
        
        // Also extract deduplication options from top-level body
        if (bodyObj.deduplicate !== undefined) options.deduplicate = bodyObj.deduplicate;
        if (bodyObj.max_items !== undefined) options.max_items = bodyObj.max_items;
        if (bodyObj.trim !== undefined) options.trim = bodyObj.trim;
        if (bodyObj.lowercase_keys !== undefined) options.lowercase_keys = bodyObj.lowercase_keys;
        if (bodyObj.schema_fields !== undefined) options.schema_fields = bodyObj.schema_fields;
        
        // Remove these params from input if present (they should be in options, not in the data)
        const cleanInput = { ...bodyObj };
        delete cleanInput.options;
        delete cleanInput.deduplicate;
        delete cleanInput.max_items;
        delete cleanInput.trim;
        delete cleanInput.lowercase_keys;
        delete cleanInput.schema_fields;
        delete cleanInput.input;
        
        const finalInput = bodyObj.input !== undefined ? inputData : cleanInput;
        
        const result = cleanData(finalInput, options);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(result, null, 2));
      } catch (e) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'Invalid JSON' }));
      }
    });
  });
  
  // Listen on specified host (0.0.0.0 for public access)
  server.listen(port, host, () => {
    console.error(`Data cleaner listening on http://${host}:${port}`);
    if (host === '0.0.0.0') {
      console.error('SECURITY: Publicly accessible - requires x402 payment');
    } else {
      console.error('SECURITY: Only accessible from localhost');
    }
    console.error(`x402 Payment: $${X402_PRICE_USDC} USD ≈ ${X402_PRICE_SATS} sats to ${WALLET_ADDRESS}`);
  });
  
  return server;
}

// Export for module usage
export { cleanData, cleanText, cleanRecords, createServer, resolveAmbiguityWithAI, CLEANING_RULES, VALIDATORS, X402_PRICE_SATS, X402_PRICE_USDC, WALLET_ADDRESS, verifyX402Payment, generatePaymentRequest };

// CLI entry point - robust Windows-compatible detection
const isMainModule = import.meta.url.startsWith('file://') 
  && process.argv[1] 
  && import.meta.url.replace('file:///', '').replace(/\//g, '\\').toLowerCase() === process.argv[1].toLowerCase();

if (isMainModule) {
  let body = '';
  process.stdin.on('data', chunk => body += chunk);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(body);
      const options = {};
      
      // Parse CLI flags cleanly
      if (process.argv.includes('--no-trim')) options.trim = false;
      if (process.argv.includes('--deduplicate')) options.deduplicate = true;
      if (process.argv.includes('--lowercase-keys')) options.lowercase_keys = true;
      if (process.argv.includes('--max-items')) {
        const idx = process.argv.indexOf('--max-items') + 1;
        options.max_items = idx > 0 && process.argv[idx] ? parseInt(process.argv[idx], 10) : 100;
      }
      
      // Server mode flags
      if (process.argv.includes('--server')) {
        const port = parseInt(process.env.PORT || '3002', 10);
        const host = process.env.HOST || '0.0.0.0';
        console.error(`Starting x402-enabled data cleaner server on ${host}:${port}`);
        console.error(`Payment: $${X402_PRICE_USDC} USD ≈ ${X402_PRICE_SATS} sats to ${WALLET_ADDRESS}`);
        createServer(port, host);
        return;
      }
      
      const result = cleanData(input, options);
      console.log(JSON.stringify(result, null, 2));
    } catch (e) {
      console.error(JSON.stringify({
        cleaned: null,
        stats: { error: 'Failed to parse input' },
        warnings: [e.message]
      }));
      process.exit(1);
    }
  });
}