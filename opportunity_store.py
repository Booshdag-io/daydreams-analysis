#!/usr/bin/env python3
"""
Centralized Opportunity Store
Persistent queue with deduplication, atomic updates, and state machine.
"""
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

PROJECT_DIR = Path(__file__).parent
STORE_FILE = PROJECT_DIR / "OPORTUNIDADES.json"
LOCK_FILE = PROJECT_DIR / "OPORTUNIDADES.lock"

VALID_STATES = [
    "DETECTADA",
    "PENDIENTE VERIFICACIÓN",
    "MONITOREO",
    "VERIFICADA",
    "BLOQUEADA",
    "DESCARTADA",
    "EN_EJECUCION",
    "ENTREGADA",
    "ACEPTADA",
    "PAGO_PENDIENTE",
    "COBRADA"
]

STATE_TRANSITIONS = {
    "DETECTADA": ["PENDIENTE VERIFICACIÓN", "DESCARTADA", "BLOQUEADA"],
    "PENDIENTE VERIFICACIÓN": ["VERIFICADA", "DESCARTADA", "BLOQUEADA", "MONITOREO"],
    "MONITOREO": ["VERIFICADA", "DESCARTADA", "BLOQUEADA", "EN_EJECUCION"],
    "VERIFICADA": ["EN_EJECUCION", "DESCARTADA", "BLOQUEADA"],
    "BLOQUEADA": ["PENDIENTE VERIFICACIÓN", "DESCARTADA"],
    "DESCARTADA": [],
    "EN_EJECUCION": ["ENTREGADA", "DESCARTADA", "BLOQUEADA"],
    "ENTREGADA": ["ACEPTADA", "PAGO_PENDIENTE", "DESCARTADA"],
    "ACEPTADA": ["PAGO_PENDIENTE", "DESCARTADA"],
    "PAGO_PENDIENTE": ["COBRADA", "DESCARTADA"],
    "COBRADA": []
}

class FileLock:
    def __init__(self, lock_path: Path, timeout: float = 10.0):
        self.lock_path = lock_path
        self.timeout = timeout
        self.fd = None

    def __enter__(self):
        start = time.time()
        while True:
            try:
                self.fd = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, str(os.getpid()).encode())
                os.close(self.fd)
                return self
            except FileExistsError:
                if time.time() - start > self.timeout:
                    raise TimeoutError(f"Could not acquire lock on {self.lock_path}")
                time.sleep(0.1)

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if self.lock_path.exists():
                self.lock_path.unlink()
        except Exception:
            pass

class OpportunityStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._cache = None
        self._cache_time = 0
        self._cache_ttl = 5  # seconds

    def _load(self) -> Dict:
        with FileLock(LOCK_FILE):
            if STORE_FILE.exists():
                with open(STORE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        return {"version": "1.0", "updated": "", "oportunidades": []}

    def _save(self, data: Dict):
        data["updated"] = datetime.now(timezone.utc).isoformat()
        with FileLock(LOCK_FILE):
            tmp_file = STORE_FILE.with_suffix(".tmp")
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            tmp_file.replace(STORE_FILE)

    def get_all(self) -> List[Dict]:
        with self._lock:
            now = time.time()
            if self._cache and now - self._cache_time < self._cache_ttl:
                return self._cache["oportunidades"]
            data = self._load()
            self._cache = data
            self._cache_time = now
            return data["oportunidades"]

    def get_by_id(self, opp_id: str) -> Optional[Dict]:
        for opp in self.get_all():
            if opp.get("id") == opp_id:
                return opp
        return None

    def exists(self, source: str, external_id: str) -> bool:
        """Check if opportunity exists by source and external ID"""
        for opp in self.get_all():
            if opp.get("canal", "").lower() == source.lower() and \
               (opp.get("id", "").endswith(external_id) or 
                opp.get("task_id") == external_id or
                opp.get("fuente", "").endswith(external_id)):
                return True
        return False

    def add(self, opportunity: Dict) -> bool:
        """Add new opportunity if not duplicate. Returns True if added."""
        required = ["id", "canal", "titulo", "estado"]
        for field in required:
            if not opportunity.get(field):
                raise ValueError(f"Missing required field: {field}")

        if opportunity["estado"] not in VALID_STATES:
            raise ValueError(f"Invalid state: {opportunity['estado']}. Must be one of {VALID_STATES}")

        with self._lock:
            data = self._load()
            existing_ids = {o["id"] for o in data["oportunidades"]}
            
            if opportunity["id"] in existing_ids:
                return False
            
            # Check for duplicate by source + external reference
            canal = opportunity["canal"]
            ext_id = opportunity.get("task_id") or opportunity.get("fuente", "").split("/")[-1]
            for o in data["oportunidades"]:
                if o.get("canal") == canal:
                    o_ext = o.get("task_id") or o.get("fuente", "").split("/")[-1]
                    if o_ext and o_ext == ext_id:
                        return False
            
            opportunity["detectado"] = opportunity.get("detectado", datetime.now(timezone.utc).isoformat())
            data["oportunidades"].append(opportunity)
            self._save(data)
            self._cache = None
            return True

    def update_state(self, opp_id: str, new_state: str, extra: Dict = None) -> bool:
        """Update opportunity state with validation. Returns True if updated."""
        if new_state not in VALID_STATES:
            raise ValueError(f"Invalid state: {new_state}")

        with self._lock:
            data = self._load()
            for opp in data["oportunidades"]:
                if opp["id"] == opp_id:
                    current_state = opp.get("estado", "DETECTADA")
                    if new_state not in STATE_TRANSITIONS.get(current_state, []):
                        raise ValueError(f"Invalid state transition: {current_state} -> {new_state}")
                    
                    opp["estado"] = new_state
                    opp["ultima_actualizacion"] = datetime.now(timezone.utc).isoformat()
                    if extra:
                        opp.update(extra)
                    self._save(data)
                    self._cache = None
                    return True
            return False

    def update(self, opp_id: str, fields: Dict) -> bool:
        """Update arbitrary fields. Returns True if updated."""
        with self._lock:
            data = self._load()
            for opp in data["oportunidades"]:
                if opp["id"] == opp_id:
                    opp.update(fields)
                    opp["ultima_actualizacion"] = datetime.now(timezone.utc).isoformat()
                    self._save(data)
                    self._cache = None
                    return True
            return False

    def get_by_state(self, state: str) -> List[Dict]:
        return [o for o in self.get_all() if o.get("estado") == state]

    def get_by_canal(self, canal: str) -> List[Dict]:
        return [o for o in self.get_all() if o.get("canal") == canal]

    def count(self) -> int:
        return len(self.get_all())

    def stats(self) -> Dict:
        opps = self.get_all()
        by_state = {}
        by_canal = {}
        for o in opps:
            s = o.get("estado", "UNKNOWN")
            c = o.get("canal", "UNKNOWN")
            by_state[s] = by_state.get(s, 0) + 1
            by_canal[c] = by_canal.get(c, 0) + 1
        return {
            "total": len(opps),
            "by_state": by_state,
            "by_canal": by_canal
        }

store = OpportunityStore()

def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python opportunity_store.py [stats|list|get <id>|add <json>|update <id> <state>]")
        return 1
    
    cmd = sys.argv[1]
    
    if cmd == "stats":
        print(json.dumps(store.stats(), indent=2))
    elif cmd == "list":
        for opp in store.get_all():
            print(f"{opp['id']} | {opp['estado']} | {opp['canal']} | {opp['titulo'][:60]}")
    elif cmd == "get" and len(sys.argv) > 2:
        opp = store.get_by_id(sys.argv[2])
        print(json.dumps(opp, indent=2) if opp else "Not found")
    elif cmd == "add" and len(sys.argv) > 2:
        opp = json.loads(sys.argv[2])
        print("Added" if store.add(opp) else "Duplicate")
    elif cmd == "update" and len(sys.argv) > 3:
        print("Updated" if store.update_state(sys.argv[2], sys.argv[3]) else "Failed")
    else:
        print("Invalid command")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())