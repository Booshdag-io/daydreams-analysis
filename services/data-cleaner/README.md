# Data Cleaner with x402 Payment

HTTP data cleaning service with x402 Payment Required support.

## Overview

This service provides deterministic data cleaning operations with a $0.01 USD per-request price via x402 protocol.

## Features

- **x402 Payment**: HTTP 402 Payment Required without payment, HTTP 200 with valid x402 token
- **Price**: $0.01 USD ≈ 1,700 sats per request
- **Wallet**: `0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF` (Base/EVM)
- **Rate Limiting**: 10 requests/minute per IP
- **Payload Limit**: 1MB maximum
- **CORS**: Enabled for public API access

## Installation

```bash
cd services/data-cleaner
npm install
```

## Usage

### Local Development

```bash
# Start server on port 3002
node index.js --server

# Or with environment variables
PORT=3002 HOST=0.0.0.0 node index.js --server
```

### Public Deployment

```bash
# Start server
node index.js --server

# Tunnel with cloudflared
cloudflared tunnel --url http://localhost:3002

# Or with ngrok
ngrok http 3002
```

## API

### POST /clean

Clean data with x402 payment.

**Without payment:**
```bash
curl -X POST http://localhost:3002/clean \
  -H "Content-Type: application/json" \
  -d '{"input": "  hello world  "}'
# Returns: 402 Payment Required
```

**With payment:**
```bash
curl -X POST http://localhost:3002/clean \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <x402_token>" \
  -d '{"input": "  hello world  "}'
# Returns: 200 OK with cleaned data
```

## Input Formats

### Raw Text
```json
{"raw_text": "  hello world  "}
```

### Records Array
```json
{
  "input": [{"name": "  John  "}],
  "options": {"trim": true}
}
```

## Response Format

```json
{
  "cleaned": {...},
  "stats": {
    "processed": 1,
    "rulesApplied": ["trim"]
  },
  "warnings": []
}
```

## x402 Payment Integration

The service expects x402 payment tokens with:
- `aud`: "data-cleaner" or `service`: "data-cleaner"
- `amount`: ≥ 0.01 USDC
- Valid expiration (`exp` claim)

## Security

- Never exposes private keys
- Uses environment variables for configuration
- Rate limiting prevents abuse
- Payload limit prevents DoS

## Testing

```bash
npm test
node -e "import('./index.js').then(m => console.log('Module loads OK'))"
```

## License

MIT - Zero cost, zero dependencies for core functionality.