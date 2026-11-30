#!/usr/bin/env node
/**
 * API Benchmark Suite for SecureBananaLabs
 * Measures latency percentiles (p50, p95, p99), RPS, error rate, and TTFB
 * Uses autocannon for load testing
 */

import autocannon from 'autocannon';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Configuration
const DEFAULT_HOST = process.env.BENCHMARK_HOST || 'http://localhost:3000';
const WARMUP_DURATION = 5; // seconds
const BENCHMARK_DURATIONS = [10, 30, 60]; // seconds
const CONCURRENCY_LEVELS = [10, 50, 100, 200];
const OUTPUT_DIR = path.join(__dirname, 'results');
const OUTPUT_FILE = path.join(OUTPUT_DIR, 'benchmark-results.json');
const THRESHOLDS_FILE = path.join(__dirname, 'thresholds.json');
const SUMMARY_FILE = path.join(OUTPUT_DIR, 'benchmark-summary.md');

// Endpoints to benchmark
const ENDPOINTS = [
  {
    name: 'health',
    method: 'GET',
    path: '/health',
    headers: {},
    body: null,
  },
  {
    name: 'jobs-list',
    method: 'GET',
    path: '/api/jobs',
    headers: {},
    body: null,
  },
  {
    name: 'auth-login',
    method: 'POST',
    path: '/api/auth/login',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: 'benchmark@test.com', password: 'benchmark123' }),
  },
  {
    name: 'jobs-create',
    method: 'POST',
    path: '/api/jobs',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: 'Benchmark Job',
      description: 'Test job for benchmarking',
      budget: 1000,
      skills: ['javascript', 'nodejs'],
    }),
  },
  {
    name: 'proposals-create',
    method: 'POST',
    path: '/api/proposals',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      jobId: 'benchmark-job-id',
      coverLetter: 'Benchmark proposal',
      proposedAmount: 500,
      estimatedDuration: 7,
    }),
  },
];

// Default thresholds for regression gate
const DEFAULT_THRESHOLDS = {
  p99_latency_ms: 2000,
  error_rate_percent: 5,
  min_rps: 10,
};

async function ensureDirectories() {
  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  }
}

function loadThresholds() {
  if (fs.existsSync(THRESHOLDS_FILE)) {
    return JSON.parse(fs.readFileSync(THRESHOLDS_FILE, 'utf-8'));
  }
  return DEFAULT_THRESHOLDS;
}

function saveThresholds(thresholds) {
  fs.writeFileSync(THRESHOLDS_FILE, JSON.stringify(thresholds, null, 2));
}

function calculatePercentiles(latencies, percentiles = [50, 95, 99]) {
  if (!latencies || latencies.length === 0) {
    return {};
  }
  const sorted = [...latencies].sort((a, b) => a - b);
  const result = {};
  for (const p of percentiles) {
    const index = Math.ceil((p / 100) * sorted.length) - 1;
    result[`p${p}`] = sorted[Math.max(0, index)];
  }
  return result;
}

function runBenchmark(instance) {
  return new Promise((resolve, reject) => {
    autocannon.track(instance, { renderProgressBar: false });
    instance.on('done', (results) => resolve(results));
    instance.on('error', (err) => reject(err));
  });
}

async function benchmarkEndpoint(endpoint, host, concurrency, duration, isWarmup = false) {
  const url = `${host}${endpoint.path}`;
  const instance = autocannon({
    url,
    method: endpoint.method,
    headers: endpoint.headers,
    body: endpoint.body,
    connections: concurrency,
    duration,
    pipelining: 1,
    bailout: 1000,
  });

  try {
    const results = await runBenchmark(instance);
    
    // Calculate metrics
    const latencies = results.latency ? results.latency.values : [];
    const percentiles = calculatePercentiles(latencies);
    
    const totalRequests = results.requests?.total || 0;
    const errors = results.errors || 0;
    const timeouts = results.timeouts || 0;
    const non2xx = results.non2xx || 0;
    const totalErrors = errors + timeouts + non2xx;
    const errorRate = totalRequests > 0 ? ((totalErrors / totalRequests) * 100).toFixed(2) : 0;
    
    const rps = results.requests?.mean || 0;
    const peakRps = results.requests?.max || 0;
    
    // TTFB calculation (approximation from latency)
    const ttfb = results.latency?.mean ? (results.latency.mean / 2).toFixed(2) : 0;

    return {
      endpoint: endpoint.name,
      method: endpoint.method,
      path: endpoint.path,
      concurrency,
      duration,
      isWarmup,
      metrics: {
        latency: {
          p50: percentiles.p50 || 0,
          p95: percentiles.p95 || 0,
          p99: percentiles.p99 || 0,
          mean: results.latency?.mean || 0,
          max: results.latency?.max || 0,
        },
        rps: {
          mean: Math.round(rps),
          peak: Math.round(peakRps),
        },
        errorRate: parseFloat(errorRate),
        ttfb: parseFloat(ttfb),
        totalRequests,
        totalErrors,
      },
    };
  } catch (error) {
    console.error(`Error benchmarking ${endpoint.name}:`, error.message);
    return {
      endpoint: endpoint.name,
      method: endpoint.method,
      path: endpoint.path,
      concurrency,
      duration,
      isWarmup,
      error: error.message,
      metrics: {
        latency: { p50: 0, p95: 0, p99: 0, mean: 0, max: 0 },
        rps: { mean: 0, peak: 0 },
        errorRate: 100,
        ttfb: 0,
        totalRequests: 0,
        totalErrors: 0,
      },
    };
  }
}

async function runFullBenchmarkSuite(host) {
  console.log('\n╔══════════════════════════════════════════════════════════════╗');
  console.log('║          SecureBananaLabs API Benchmark Suite               ║');
  console.log('╚══════════════════════════════════════════════════════════════╝\n');
  
  console.log(`Target host: ${host}`);
  console.log(`Concurrency levels: ${CONCURRENCY_LEVELS.join(', ')}`);
  console.log(`Durations: ${BENCHMARK_DURATIONS.join(', ')}s`);
  console.log(`Endpoints: ${ENDPOINTS.map(e => e.name).join(', ')}\n`);

  const allResults = [];
  let hasErrors = false;

  // Warmup runs
  console.log('🔥 Running warmup...');
  for (const endpoint of ENDPOINTS) {
    await benchmarkEndpoint(endpoint, host, 10, WARMUP_DURATION, true);
  }
  console.log('✅ Warmup complete\n');

  // Main benchmark runs
  for (const duration of BENCHMARK_DURATIONS) {
    for (const concurrency of CONCURRENCY_LEVELS) {
      console.log(`\n📊 Benchmarking: concurrency=${concurrency}, duration=${duration}s`);
      
      for (const endpoint of ENDPOINTS) {
        process.stdout.write(`  ${endpoint.name}... `);
        const result = await benchmarkEndpoint(endpoint, host, concurrency, duration);
        allResults.push(result);
        
        if (result.error) {
          console.log(`❌ ERROR`);
          hasErrors = true;
        } else {
          console.log(`✅ p99=${result.metrics.latency.p99}ms RPS=${result.metrics.rps.mean} err=${result.metrics.errorRate}%`);
        }
      }
    }
  }

  return { results: allResults, hasErrors };
}

function generateSummaryTable(results) {
  const lines = [];
  lines.push('# Benchmark Results Summary\n');
  lines.push('| Endpoint | Concurrency | Duration | p50 (ms) | p95 (ms) | p99 (ms) | RPS (avg) | RPS (peak) | Error % | TTFB (ms) |');
  lines.push('|----------|-------------|----------|----------|----------|----------|-----------|------------|---------|-----------|');
  
  for (const r of results) {
    if (r.isWarmup || r.error) continue;
    const m = r.metrics;
    lines.push(`| ${r.endpoint} | ${r.concurrency} | ${r.duration}s | ${m.latency.p50} | ${m.latency.p95} | ${m.latency.p99} | ${m.rps.mean} | ${m.rps.peak} | ${m.errorRate} | ${m.ttfb} |`);
  }
  
  return lines.join('\n');
}

function generateJsonOutput(results, host) {
  const summary = {};
  
  for (const r of results) {
    if (r.isWarmup) continue;
    const key = `${r.endpoint}_c${r.concurrency}_d${r.duration}`;
    summary[key] = {
      endpoint: r.endpoint,
      method: r.method,
      path: r.path,
      concurrency: r.concurrency,
      duration: r.duration,
      metrics: r.metrics,
    };
  }

  return {
    metadata: {
      timestamp: new Date().toISOString(),
      host,
      tool: 'autocannon',
      nodeVersion: process.version,
      platform: process.platform,
    },
    results: summary,
  };
}

function checkRegressionGate(results, thresholds) {
  let failed = false;
  const failures = [];

  for (const r of results) {
    if (r.isWarmup || r.error) continue;
    
    const p99 = r.metrics.latency.p99;
    const errorRate = r.metrics.errorRate;
    const rps = r.metrics.rps.mean;

    if (p99 > thresholds.p99_latency_ms) {
      failed = true;
      failures.push(`${r.endpoint} (c${r.concurrency}d${r.duration}): p99=${p99}ms > ${thresholds.p99_latency_ms}ms`);
    }
    if (errorRate > thresholds.error_rate_percent) {
      failed = true;
      failures.push(`${r.endpoint} (c${r.concurrency}d${r.duration}): errorRate=${errorRate}% > ${thresholds.error_rate_percent}%`);
    }
    if (rps < thresholds.min_rps) {
      failed = true;
      failures.push(`${r.endpoint} (c${r.concurrency}d${r.duration}): RPS=${rps} < ${thresholds.min_rps}`);
    }
  }

  return { failed, failures };
}

async function main() {
  await ensureDirectories();
  
  const host = process.argv[2] || DEFAULT_HOST;
  const thresholds = loadThresholds();
  
  // Save default thresholds if not exist
  if (!fs.existsSync(THRESHOLDS_FILE)) {
    saveThresholds(thresholds);
    console.log(`Created default thresholds at ${THRESHOLDS_FILE}`);
  }

  try {
    const { results, hasErrors } = await runFullBenchmarkSuite(host);
    
    // Generate outputs
    const jsonOutput = generateJsonOutput(results, host);
    fs.writeFileSync(OUTPUT_FILE, JSON.stringify(jsonOutput, null, 2));
    console.log(`\n📄 Results saved to: ${OUTPUT_FILE}`);
    
    const summaryTable = generateSummaryTable(results);
    fs.writeFileSync(SUMMARY_FILE, summaryTable);
    console.log(`📄 Summary saved to: ${SUMMARY_FILE}`);
    
    // Print summary to console
    console.log('\n' + '='.repeat(60));
    console.log('BENCHMARK SUMMARY');
    console.log('='.repeat(60));
    console.log(summaryTable);
    
    // Regression gate check
    const { failed, failures } = checkRegressionGate(results, thresholds);
    if (failed) {
      console.log('\n❌ REGRESSION GATE FAILED:');
      failures.forEach(f => console.log(`  - ${f}`));
      process.exit(1);
    } else {
      console.log('\n✅ REGRESSION GATE PASSED: All metrics within thresholds');
    }
    
    if (hasErrors) {
      console.log('\n⚠️  Some benchmarks had errors (see results)');
      process.exit(1);
    }
    
    console.log('\n✅ Benchmark suite completed successfully');
    process.exit(0);
    
  } catch (error) {
    console.error('\n❌ Benchmark suite failed:', error);
    process.exit(1);
  }
}

main();