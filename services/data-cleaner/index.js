#!/usr/bin/env node
/**
 * Data Cleaner Prototype
 * Deterministic cleaning before using AI models (only for ambiguity resolution)
 * 
 * SECURITY: Never processes wallet data, keys, mnemonics, or sensitive financial info
 * 
 * Usage:
 *   echo '{"input": "..."}' | node index.js
 *   curl -X POST http://localhost:3001/clean -d '{"input": "..."}'
 */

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
  
  if (rules.max_items && Array.isArray(cleaned)) {
    stats.filtered = stats.cleaned - cleaned.length;
    cleaned = CLEANING_RULES.max_items(cleaned, rules.max_items);
  }
  
  return { cleaned, stats, warnings: stats.warnings };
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

// HTTP server (localhost only, no public exposure)
function createServer(port = 3001) {
  const http = require('http');
  const server = http.createServer((req, res) => {
    // Only accept POST
    if (req.method !== 'POST') {
      res.writeHead(405, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'Method not allowed' }));
      return;
    }
    
    let body = '';
    req.on('data', chunk => body += chunk);
    req.on('end', () => {
      try {
        const input = JSON.parse(body);
        const result = cleanData(input);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(result, null, 2));
      } catch (e) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'Invalid JSON' }));
      }
    });
  });
  
  // Only listen on localhost
  server.listen(port, '127.0.0.1', () => {
    console.error(`Data cleaner listening on http://127.0.0.1:${port}`);
    console.error('SECURITY: Only accessible from localhost');
  });
  
  return server;
}

// Export for module usage
export { cleanData, cleanText, cleanRecords, createServer, CLEANING_RULES, VALIDATORS };

// CLI entry point
if (import.meta.url === `file://${process.argv[1]}`) {
  let body = '';
  process.stdin.on('data', chunk => body += chunk);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(body);
      const options = {};
      // Parse flags
      if (process.argv.includes('--trim') === false) options.trim = true;
      if (process.argv.includes('--deduplicate')) options.deduplicate = true;
      if (process.argv.includes('--lowercase-keys')) options.lowercase_keys = true;
      if (process.argv.includes('--max-items')) {
        const idx = process.argv.indexOf('--max-items') + 1;
        options.max_items = idx > 0 ? parseInt(process.argv[idx]) : 100;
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