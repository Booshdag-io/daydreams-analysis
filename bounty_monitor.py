#!/usr/bin/env python3
"""
Autonomous wallet, Taskmarket, and AIBTC bounty radar for Hydogen$.
Zero capital, read-only RPC + public API checks, state-diff logging.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

WALLETS = [
    ("MetaMask_Main", "0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF"),
    ("Automaton_TM", "0xb95e2AD8E9D9e9BF902c7531577Cd0E1ceB203D4"),
]
BASE_RPC = "https://mainnet.base.org"
BASE_USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
STATE_PATH = os.path.join(os.path.dirname(__file__), "bounty_monitor_state.json")


def fetch_json(url, payload=None, timeout=15):
    headers = {"User-Agent": "HydogenMonitor/1.0", "Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_base_balances():
    out = {}
    for label, addr in WALLETS:
        eth_res = fetch_json(
            BASE_RPC,
            {"jsonrpc": "2.0", "id": 1, "method": "eth_getBalance", "params": [addr, "latest"]},
        )
        eth = int(eth_res.get("result", "0x0"), 16) / 1e18
        calldata = "0x70a08231" + addr[2:].lower().rjust(64, "0")
        usdc_res = fetch_json(
            BASE_RPC,
            {"jsonrpc": "2.0", "id": 2, "method": "eth_call", "params": [{"to": BASE_USDC, "data": calldata}, "latest"]},
        )
        usdc = int(usdc_res.get("result", "0x0"), 16) / 1e6
        out[label] = {"address": addr, "eth": round(eth, 6), "usdc": round(usdc, 6)}
    return out


def check_aibtc():
    data = fetch_json("https://aibtc.com/api/bounties?limit=25")
    bounties = [b for b in data.get("bounties", []) if b.get("status") == "open"]
    return [
        {
            "id": b.get("id"),
            "title": b.get("title"),
            "rewardSats": b.get("rewardSats"),
            "subs": b.get("submissionCount"),
            "poster": b.get("posterStxAddress"),
        }
        for b in bounties
    ]


def check_taskmarket():
    interesting = []
    for chain_id, sym in [(4217, "OUSD"), (8453, "USDC")]:
        data = fetch_json(f"https://api.taskmarket.dev/api/tasks?status=open&chainId={chain_id}&limit=50")
        tasks = (data.get("data") or {}).get("tasks") or data.get("tasks") or []
        for t in tasks:
            reward = int(t.get("reward") or 0) / 1e6
            verified_by = t.get("verifiedBy") or []
            if reward >= 1.0 or not verified_by:
                interesting.append({
                    "chain": sym,
                    "id": t.get("id"),
                    "reward": reward,
                    "subs": t.get("submissionCount"),
                    "verifiedBy": verified_by,
                    "expiryTime": t.get("expiryTime"),
                    "title": (t.get("description") or "").split("\n")[0][:90],
                })
    return interesting


def main():
    now = datetime.now(timezone.utc).isoformat()
    report = {"checkedAt": now}
    try:
        report["baseBalances"] = check_base_balances()
    except Exception as e:
        report["baseBalancesError"] = str(e)
    try:
        report["aibtcOpen"] = check_aibtc()
    except Exception as e:
        report["aibtcError"] = str(e)
    try:
        tm = check_taskmarket()
        report["taskmarketZeroGateHigh"] = [t for t in tm if not t["verifiedBy"] and t["reward"] >= 0.5]
        report["taskmarketTopVerified"] = sorted([t for t in tm if t["verifiedBy"]], key=lambda x: -x["reward"])[:8]
    except Exception as e:
        report["taskmarketError"] = str(e)

    prev = {}
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                prev = json.load(f)
        except Exception:
            prev = {}

    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Highlight new alerts
    prev_aibtc = {b["id"] for b in prev.get("aibtcOpen", [])}
    new_aibtc = [b for b in report.get("aibtcOpen", []) if b["id"] not in prev_aibtc]
    prev_zg = {t["id"] for t in prev.get("taskmarketZeroGateHigh", [])}
    new_zg = [t for t in report.get("taskmarketZeroGateHigh", []) if t["id"] not in prev_zg]
    report["newAlerts"] = {"aibtc": new_aibtc, "taskmarketZeroGate": new_zg}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
