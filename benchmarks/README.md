# Benchmark Suite

API performance benchmarking for SecureBananaLabs platform.

## Quick Start

```bash
# Install dependencies (from repo root)
npm install

# Start the API server (in one terminal)
npm run dev -w apps/api

# Run benchmarks (in another terminal)
npm run benchmark -w apps/api
```

## Configuration

Copy the template and adjust:
```bash
cp benchmarks/.env.benchmark.template benchmarks/.env.benchmark
# Edit benchmarks/.env.benchmark
```

Environment variables:
- `BENCHMARK_HOST` - Target API host (default: http://localhost:3000)
- `BENCHMARK_TOKEN` - Test token for auth-protected routes (optional)

## What Gets Measured

For each endpoint at each concurrency/duration combination:
- **Latency percentiles**: p50, p95, p99 (ms)
- **Throughput**: Requests per second (mean & peak)
- **Error rate**: Percentage of failed requests
- **TTFB**: Time to First Byte (approximated)

## Endpoints Tested

| Endpoint | Method | Path | Auth Required |
|----------|--------|------|---------------|
| Health Check | GET | /health | No |
| Jobs List | GET | /api/jobs | No |
| Auth Login | POST | /api/auth/login | No |
| Jobs Create | POST | /api/jobs | Yes |
| Proposals Create | POST | /api/proposals | Yes |

## Test Matrix

- **Concurrency**: 10, 50, 100, 200
- **Duration**: 10s, 30s, 60s
- **Warmup**: 5s at concurrency 10 (per endpoint)

## Output

Results are written to:
- `benchmarks/results/benchmark-results.json` - Full machine-readable results
- `benchmarks/results/benchmark-summary.md` - Human-readable summary table

## Regression Gate

CI runs a smoke benchmark and fails if:
- p99 latency > 2000ms (configurable in `benchmarks/thresholds.json`)
- Error rate > 5%
- RPS < 10

## Requirements

- Node.js 18+
- Running API server at target host
- Network access to target host