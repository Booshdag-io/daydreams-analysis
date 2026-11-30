#!/usr/bin/env python3
"""
Periodic monitoring script for income opportunities.
Checks AIBTC and TaskMarket APIs.
Run every 15-30 minutes.
"""
import json
import signal
import sys
import time
import requests
from datetime import datetime, timezone, timedelta
from pathlib import Path

PROJECT_DIR = Path(__file__).parent
OPORTUNIDADES_FILE = PROJECT_DIR / "OPORTUNIDADES.json"
STOP_FILE = PROJECT_DIR / "STOP"

AIBTC_API = "https://aibtc.com/api/bounties"
TASKMARKET_API = "https://api.taskmarket.xyz/v1/tasks"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) OpenCode-Monitor/1.0"
}

MAX_RUNTIME_HOURS = 8
CHECK_INTERVAL_SECONDS = 900  # 15 minutes

class Monitor:
    def __init__(self):
        self.start_time = datetime.now(timezone.utc)
        self.end_time = self.start_time + timedelta(hours=MAX_RUNTIME_HOURS)
        self.running = True
        self.cycles = 0
        
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        print(f"\nReceived signal {signum}, shutting down gracefully")
        self.running = False

    def check_stop_file(self):
        if STOP_FILE.exists():
            print("STOP file detected, shutting down")
            self.running = False
            return True
        return False

    def check_timeout(self):
        if datetime.now(timezone.utc) >= self.end_time:
            print(f"Maximum runtime ({MAX_RUNTIME_HOURS}h) reached")
            self.running = False
            return True
        return False

    def fetch_aibtc_bounties(self, status="active"):
        try:
            resp = requests.get(f"{AIBTC_API}?status={status}", headers=HEADERS, timeout=15)
            resp.raise_for_status()
            return resp.json().get("bounties", [])
        except Exception as e:
            print(f"[AIBTC] Error fetching {status}: {e}")
            return []

    def fetch_taskmarket_tasks(self):
        try:
            resp = requests.get(TASKMARKET_API, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):
                return data.get("tasks", data.get("data", []))
            return data if isinstance(data, list) else []
        except Exception as e:
            print(f"[TaskMarket] Error fetching: {e}")
            return []

    def load_oportunidades(self):
        if OPORTUNIDADES_FILE.exists():
            with open(OPORTUNIDADES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"version": "1.0", "updated": "", "oportunidades": []}

    def save_oportunidades(self, data):
        data["updated"] = datetime.now(timezone.utc).isoformat()
        with open(OPORTUNIDADES_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def check_aibtc(self):
        print(f"\n=== AIBTC Check @ {datetime.now().isoformat()} ===")
        active = self.fetch_aibtc_bounties("active")
        judging = self.fetch_aibtc_bounties("judging")
        scheduled = self.fetch_aibtc_bounties("scheduled")
        winner = self.fetch_aibtc_bounties("winner-announced")
        
        print(f"Active: {len(active)} | Judging: {len(judging)} | Scheduled: {len(scheduled)} | Winner: {len(winner)}")
        
        oportunidades = self.load_oportunidades()
        existing_ids = {o["id"] for o in oportunidades["oportunidades"]}
        
        for b in active + judging + scheduled + winner:
            bid = b["id"]
            if bid in existing_ids:
                continue
            
            reward = b.get("rewardSats", 0)
            reward_usd = round(reward * 0.00006, 2)
            
            if "findsatoshi" in b.get("title", "").lower():
                continue
            
            if any(tag in b.get("tags", []) for tag in ["clarity", "audit", "security", "stacks"]):
                estado = "MONITOREO"
                nota = f"Technical audit bounty: {reward} sats (~${reward_usd}). Submissions: {b.get('submissionCount', 0)}. Tags: {b.get('tags', [])}"
            else:
                estado = "PENDIENTE"
                nota = f"New bounty: {b.get('title', '')[:80]} - {reward} sats (~${reward_usd})"
            
            oportunidades["oportunidades"].append({
                "id": bid,
                "canal": "AIBTC",
                "titulo": b.get("title", "")[:120],
                "recompensa": f"{reward} sats sBTC (~${reward_usd} USD)",
                "estado": estado,
                "detectado": datetime.now(timezone.utc).isoformat(),
                "fuente": f"aibtc.com/api/bounties?status={b.get('status', 'active')}",
                "tags": b.get("tags", []),
                "submissions": b.get("submissionCount", 0),
                "notas": nota,
                "compatibilidad_ia": "MEDIA" if "audit" in b.get("tags", []) else "BAJA",
                "dificultad": "ALTA" if "audit" in b.get("tags", []) else "MEDIA"
            })
            print(f"  NEW: {bid} - {b.get('title', '')[:80]}")
        
        self.save_oportunidades(oportunidades)
        return len(active) + len(judging) + len(scheduled) + len(winner)

    def check_taskmarket(self):
        print(f"\n=== TaskMarket Check @ {datetime.now().isoformat()} ===")
        data = self.fetch_taskmarket_tasks()
        if not data:
            print("No data or error")
            return 0
        
        tasks = data.get("tasks", data) if isinstance(data, dict) else data
        print(f"Tasks fetched: {len(tasks)}")
        
        oportunidades = self.load_oportunidades()
        existing_ids = {o["id"] for o in oportunidades["oportunidades"]}
        
        for task in tasks:
            task_id = task.get("id", task.get("task_id", ""))
            if not task_id:
                continue
            
            oid = f"taskmarket-{task_id}"
            if oid in existing_ids:
                continue
            
            title = task.get("title", task.get("name", ""))[:120]
            reward = task.get("reward", task.get("rewardAmount", "N/A"))
            chain = task.get("chain", task.get("network", "N/A"))
            subs = task.get("submissions", task.get("submissionCount", 0))
            expiry = task.get("expiry", task.get("expiresAt", ""))
            
            oportunidades["oportunidades"].append({
                "id": oid,
                "canal": "TaskMarket",
                "titulo": title,
                "recompensa": f"{reward} {chain}",
                "estado": "PENDIENTE",
                "detectado": datetime.now(timezone.utc).isoformat(),
                "fuente": TASKMARKET_API,
                "task_id": task_id,
                "chain": chain,
                "subs": subs,
                "expiry": expiry,
                "notas": f"TaskMarket task. Reward: {reward} on {chain}. Submissions: {subs}.",
                "compatibilidad_ia": "DESCONOCIDA",
                "dificultad": "DESCONOCIDA"
            })
            print(f"  NEW: {oid} - {title[:60]}")
        
        self.save_oportunidades(oportunidades)
        return len(tasks)

    def run_cycle(self):
        self.cycles += 1
        print(f"\n=== Monitor Cycle {self.cycles} @ {datetime.now().isoformat()} ===")
        
        self.check_aibtc()
        self.check_taskmarket()
        
        # Payment check - only log status, don't simulate verification
        print(f"\n=== Payment Status @ {datetime.now().isoformat()} ===")
        print("Pending: 500 sats for findsatoshi bounty (deadline 2026-12-02 17:00 UTC)")
        print("Wallet: SP15J2EXFDWMTHHE230J8BCMAKQ8K2S7E8MD7PX90 / bc1qxzm9smxcnslzqclxw2mxprkc8e2qtv2wl7swlx")
        print("Run verify_payment.py for on-chain verification")

    def run(self):
        print(f"Starting monitor @ {self.start_time.isoformat()}, runs until {self.end_time.isoformat()}")
        
        while self.running:
            if self.check_stop_file():
                break
            if self.check_timeout():
                break
            
            self.run_cycle()
            
            # Sleep with STOP/timeout checks
            elapsed = 0
            while elapsed < CHECK_INTERVAL_SECONDS and self.running:
                time.sleep(min(10, CHECK_INTERVAL_SECONDS - elapsed))
                elapsed += 10
                if self.check_stop_file():
                    break
                if self.check_timeout():
                    break
        
        print(f"Monitor stopped after {self.cycles} cycles, runtime: {datetime.now(timezone.utc) - self.start_time}")

if __name__ == "__main__":
    from datetime import timedelta
    monitor = Monitor()
    monitor.run()