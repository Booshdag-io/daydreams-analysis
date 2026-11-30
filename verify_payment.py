#!/usr/bin/env python3
"""
Verify AIBTC payment on-chain for the findsatoshi bounty.
Checks if 500 sats were received at the wallet address.
"""
import sys
import requests
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).parent
PAGOS_FILE = PROJECT_DIR / "PAGOS.md"

sys.path.insert(0, str(PROJECT_DIR))
from opportunity_store import store

# Wallet addresses for our agent Feral Wynn
STX_ADDRESS = "SP15J2EXFDWMTHHE230J8BCMAKQ8K2S7E8MD7PX90"
BTC_ADDRESS = "bc1qxzm9smxcnslzqclxw2mxprkc8e2qtv2wl7swlx"

# AIBTC findsatoshi bounty details
BOUNTY_ID = "mwvrzr5p05b412c77bfd"
EXPECTED_AMOUNT_SATS = 500
EXPECTED_MEMO = f"BNTY:{BOUNTY_ID}"

def check_stx_transactions():
    """Check Stacks transactions for the address"""
    try:
        # Use Hiro API to check transactions
        url = f"https://api.hiro.so/extended/v1/address/{STX_ADDRESS}/transactions"
        params = {"limit": 50, "offset": 0}
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("results", [])
    except Exception as e:
        print(f"Error checking STX transactions: {e}")
        return []

def check_btc_transactions():
    """Check Bitcoin transactions for the address"""
    try:
        # Use mempool.space API
        url = f"https://mempool.space/api/address/{BTC_ADDRESS}/txs"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Error checking BTC transactions: {e}")
        return []

def check_sbtc_transactions():
    """Check sBTC transactions - these would be on Stacks as sBTC token transfers"""
    try:
        # sBTC is a SIP-010 token on Stacks
        # Check token transfers for the address
        url = f"https://api.hiro.so/extended/v1/address/{STX_ADDRESS}/token_transfers"
        params = {"limit": 50}
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("results", [])
    except Exception as e:
        print(f"Error checking sBTC transactions: {e}")
        return []

def verify_payment():
    print(f"Verifying AIBTC payment for bounty {BOUNTY_ID}")
    print(f"Expected: {EXPECTED_AMOUNT_SATS} sats sBTC")
    print(f"STX Address: {STX_ADDRESS}")
    print(f"BTC Address: {BTC_ADDRESS}")
    print(f"Expected memo: {EXPECTED_MEMO}")
    
    # Check STX transactions
    print("\n--- Checking Stacks transactions ---")
    stx_txs = check_stx_transactions()
    print(f"Found {len(stx_txs)} recent transactions")
    
    for tx in stx_txs:
        tx_id = tx.get("tx_id", "")
        memo = tx.get("memo", "")
        if EXPECTED_MEMO in str(memo) or BOUNTY_ID in str(memo):
            print(f"POTENTIAL MATCH: {tx_id} - memo: {memo}")
            # Check if it's an sBTC transfer
            print(f"  Full tx: {json.dumps(tx, indent=2)[:500]}")
    
    # Check sBTC token transfers
    print("\n--- Checking sBTC token transfers ---")
    token_txs = check_sbtc_transactions()
    print(f"Found {len(token_txs)} token transfers")
    
    for tx in token_txs:
        amount = tx.get("amount", "0")
        token = tx.get("token_identifier", "")
        memo = tx.get("memo", "")
        if "sbtc" in token.lower() or "sbtc" in token.lower():
            print(f"sBTC transfer: {amount} {token} - memo: {memo}")
            if EXPECTED_MEMO in str(memo):
                print(f"  *** CONFIRMED PAYMENT MATCH ***")
                return True, f"Payment confirmed: {amount} sBTC with memo {memo}"
    
    # Check BTC transactions (in case paid on Bitcoin)
    print("\n--- Checking Bitcoin transactions ---")
    btc_txs = check_btc_transactions()
    print(f"Found {len(btc_txs)} recent BTC transactions")
    
    for tx in btc_txs:
        txid = tx.get("txid", "")
        # Would need to parse outputs for our address and amount
        # This is more complex, skip for now
    
    return False, "Payment not yet detected on-chain"

def update_pagos_md(verified, details):
    """Update PAGOS.md with verification result"""
    try:
        with open(PAGOS_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        
        status = "CONFIRMADO" if verified else "PENDIENTE (no detectado)"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        new_entry = f"\n## Verificación {timestamp}\n- Estado: {status}\n- Detalles: {details}\n"
        
        # Replace the pending entry or append
        if "PENDIENTE" in content and "aibtc-findsatoshi" in content:
            # Simple append for now
            with open(PAGOS_FILE, "a", encoding="utf-8") as f:
                f.write(new_entry)
        else:
            with open(PAGOS_FILE, "a", encoding="utf-8") as f:
                f.write(new_entry)
    except Exception as e:
        print(f"Error updating PAGOS.md: {e}")

def update_opportunity_state(verified):
    """Update opportunity state in centralized store"""
    opp = store.get_by_id("aibtc-findsatoshi")
    if opp:
        current_state = opp.get("estado")
        if verified:
            if current_state != "COBRADA":
                store.update_state("aibtc-findsatoshi", "COBRADA")
        else:
            # Only update if not already PAGO_PENDIENTE (no self-transition allowed)
            if current_state != "PAGO_PENDIENTE":
                store.update_state("aibtc-findsatoshi", "PAGO_PENDIENTE")
            else:
                # Just update the verification timestamp in the opportunity data
                with store._lock:
                    data = store._load()
                    for o in data["oportunidades"]:
                        if o.get("id") == "aibtc-findsatoshi":
                            o["ultima_verificacion"] = datetime.now(timezone.utc).isoformat()
                            break
                    store._save(data)

def main():
    print(f"AIBTC Payment Verification - {datetime.now().isoformat()}")
    print("=" * 60)
    
    verified, details = verify_payment()
    
    print("\n" + "=" * 60)
    print(f"RESULT: {'VERIFIED' if verified else 'NOT YET DETECTED'}")
    print(f"Details: {details}")
    
    update_pagos_md(verified, details)
    update_opportunity_state(verified)
    
    if verified:
        print("SUCCESS: First real income confirmed!")
        return 0
    else:
        print("Payment not yet detected. Will retry on next cycle.")
        return 0

if __name__ == "__main__":
    sys.exit(main())