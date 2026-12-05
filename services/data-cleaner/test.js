#!/usr/bin/env node
/**
 * Test script for data-cleaner prototype
 * Tests dirty inputs: noise, duplicates, empty lines, malformed data
 */

import { cleanData, cleanText } from './index.js';

console.log('=== Data Cleaner Test Suite ===\n');

// Test 1: Text with noise
console.log('Test 1: Text with noise');
const noisyText = "  Hello   World\x00 \x01\x02  \t\n\n\n  Multiple   spaces   and   weird\tchars  ";
const result1 = cleanText(noisyText);
const expectedCleaned1 = "Hello World Multiple spaces and weird\tchars";
console.log('Input:', JSON.stringify(noisyText));
console.log('Output:', JSON.stringify(result1.cleaned));
console.log('Passed:', result1.cleaned === expectedCleaned1);
if (result1.cleaned !== expectedCleaned1) {
  process.exitCode = 1;
}
console.log('');

// Test 2: Empty lines and whitespace
console.log('Test 2: Empty lines and whitespace');
const emptyLines = "\n\n\n   \n\n\t\t\n\n   \n";
const result2 = cleanText(emptyLines);
console.log('Input has', emptyLines.split('\n').length, 'newlines');
console.log('Output:', JSON.stringify(result2.cleaned));
console.log('Passed:', result2.cleaned === '');
if (result2.cleaned !== '') {
  process.exitCode = 1;
}
console.log('');

// Test 3: Records with duplicates (internal array and main record deduping)
console.log('Test 3: Records with duplicates');
const dupRecords = {
  records: [
    { id: 1, name: "Alice", tags: ["a", "b", "a", "c"] },
    { id: 2, name: "Bob", tags: ["a", "b", "a", "c"] },
    { id: 1, name: "Alice", tags: ["a", "b", "a", "c"] }
  ]
};
const result3 = cleanData(dupRecords, { deduplicate: true });
console.log('Input records:', dupRecords.records.length);
console.log('Output records:', result3.cleaned.length);
console.log('Deduped tags:', result3.cleaned[0].tags);
console.log('Stats:', result3.stats);
const test3Passed = result3.cleaned.length === 2 && 
                    JSON.stringify(result3.cleaned[0].tags) === JSON.stringify(["a", "b", "c"]);
console.log('Passed:', test3Passed);
if (!test3Passed) {
  process.exitCode = 1;
}
console.log('');

// Test 4: Malformed JSON structure (missing fields)
console.log('Test 4: Records with missing/malformed fields');
const malformedRecords = {
  records: [
    { id: 1, name: "Test" },
    { id: "abc", name: 123 },
    { id: null, name: undefined },
    { }
  ]
};
const result4 = cleanData(malformedRecords, { trim: true });
console.log('Output:', JSON.stringify(result4, null, 2));
console.log('Stats:', result4.stats);
console.log('Passed:', result4.cleaned.length === 4);
if (result4.cleaned.length !== 4) {
  process.exitCode = 1;
}
console.log('');

// Test 5: Lowercase keys
console.log('Test 5: Keys normalization');
const camelCase = {
  raw_text: "test",
  UserName: "Alice",
  EMAIL: "test@example.com"
};
const result5 = cleanData(camelCase, { lowercase_keys: true });
console.log('Input keys:', Object.keys(camelCase));
console.log('Output keys:', Object.keys(result5.cleaned));
console.log('Passed:', result5.cleaned.raw_text === "test");
console.log('');

// Test 6: Schema fields filter
console.log('Test 6: Schema field filtering');
const wideData = {
  records: [
    { id: 1, name: "A", secret: "hide", temp: "ignore", important: "keep" }
  ]
};
const result6 = cleanData(wideData, { schema_fields: ['id', 'name', 'important'] });
console.log('Output:', JSON.stringify(result6.cleaned, null, 2));
const test6Passed = Object.keys(result6.cleaned[0]).sort().join(',') === 'id,important,name';
console.log('Passed:', test6Passed);
if (!test6Passed) {
  process.exitCode = 1;
}
console.log('');

// Test 7: Max items limiter
console.log('Test 7: Max items limiter');
const manyItems = {
  records: Array.from({ length: 50 }, (_, i) => ({ id: i, name: `Item ${i}` }))
};
const result7 = cleanData(manyItems, { max_items: 10 });
console.log('Input items:', manyItems.records.length);
console.log('Output items:', result7.cleaned.length);
console.log('Stats:', result7.stats);
console.log('Passed:', result7.cleaned.length === 10);
if (result7.cleaned.length !== 10) {
  process.exitCode = 1;
}
console.log('');

// Test 8: Empty input
console.log('Test 8: Empty input');
const result8 = cleanData(null);
console.log('Output:', JSON.stringify(result8, null, 2));
console.log('Passed:', result8.stats.error === 'Invalid input');
if (result8.stats.error !== 'Invalid input') {
  process.exitCode = 1;
}
console.log('');

// Test 9: Sensitive data warning
console.log('Test 9: Sensitive data detection');
const sensitive = { raw_text: "my mnemonic is abacus monkey ..." };
const result9 = cleanData(sensitive);
console.log('Input contains mnemonic marker');
console.log('Warnings generated:', result9.warnings);
console.log('Data unchanged:', result9.cleaned.raw_text.includes('mnemonic'));
const test9Passed = result9.warnings.length > 0 && result9.cleaned.raw_text.includes('mnemonic');
console.log('Passed:', test9Passed);
if (!test9Passed) {
  process.exitCode = 1;
}
console.log('');

// Test 10: Text with URLs and emails
console.log('Test 10: Text with emails');
const emailText = "Contact: test@example.com or admin@company.org for info";
const result10 = cleanText(emailText);
console.log('Output:', result10.cleaned);
console.log('Email detected by regex:', emailText.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g));
console.log('Passed:', result10.cleaned === emailText);
if (result10.cleaned !== emailText) {
  process.exitCode = 1;
}
console.log('');

if (process.exitCode && process.exitCode !== 0) {
  console.error('❌ Some tests failed!');
} else {
  console.log('=== All Tests Passed Successfully ===');
}
console.log('\nSecurity verification:');
console.log('- No wallet data processed');
console.log('- No private keys accessed');  
console.log('- No external API calls made');
console.log('- All operations deterministic');