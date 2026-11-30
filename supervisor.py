#!/usr/bin/env python3
"""
Local Supervisor for Autonomous Income Generation Mission
Runs continuously for up to 8 hours, manages monitoring, exploration, and recovery.
"""
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from threading import Thread

PROJECT_DIR = Path(__file__).parent
STOP_FILE = PROJECT_DIR / "STOP"
LOG_FILE = PROJECT_DIR / "supervisor.log"
STATE_FILE = PROJECT_DIR / "supervisor_state.json"
PID_FILE = PROJECT_DIR / "supervisor.pid"
HEARTBEAT_FILE = PROJECT_DIR / "supervisor_heartbeat.json"

MAX_RUNTIME_HOURS = 8
CHECK_INTERVAL_SECONDS = 900  # 15 minutes
STOP_CHECK_INTERVAL = 10  # check STOP file every 10 seconds during sleep
AIBTC_PAYMENT_DEADLINE = datetime(2026, 12, 2, 17, 0, 0, tzinfo=timezone.utc)

MAX_RETRIES = 3
BASE_BACKOFF_SECONDS = 30

class Supervisor:
    def __init__(self):
        self.start_time = datetime.now(timezone.utc)
        self.end_time = self.start_time + timedelta(hours=MAX_RUNTIME_HOURS)
        self.running = True
        self.cycles = 0
        self.errors = []
        self.last_aibtc_check = None
        self.last_taskmarket_check = None
        self.last_github_check = None
        self.last_freelance_check = None
        self.payment_verified = False
        self.pid = os.getpid()
        self.task_retries = {}
        
        # Check for existing supervisor process
        self._check_existing_process()
        
        # Register signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self._write_pid()
        self._load_state()
        self._log(f"Supervisor started at {self.start_time.isoformat()}, runs until {self.end_time.isoformat()}, PID: {self.pid}")
        self._write_heartbeat("started")

    def _check_existing_process(self):
        """Check if another supervisor instance is running"""
        if PID_FILE.exists():
            try:
                existing_pid = int(PID_FILE.read_text().strip())
                if existing_pid != self.pid:
                    # Check if process is still running
                    try:
                        os.kill(existing_pid, 0)  # Signal 0 just checks existence
                        self._log(f"Another supervisor instance running (PID: {existing_pid}), exiting")
                        sys.exit(1)
                    except (ProcessLookupError, OSError) as e:
                        # Process not running (ProcessLookupError on Unix, OSError on Windows)
                        # or other error - stale PID file, remove it
                        self._log(f"Stale PID file found (PID: {existing_pid}): {e}, removing")
                        PID_FILE.unlink()
            except Exception as e:
                self._log(f"Error checking existing PID file: {e}")

    def _signal_handler(self, signum, frame):
        self._log(f"Received signal {signum}, shutting down gracefully")
        self.running = False

    def _write_pid(self):
        try:
            with open(PID_FILE, "w") as f:
                f.write(str(self.pid))
        except Exception as e:
            self._log(f"Error writing PID file: {e}")

    def _remove_pid(self):
        try:
            if PID_FILE.exists():
                PID_FILE.unlink()
        except Exception:
            pass

    def _write_heartbeat(self, status="running", extra=None):
        hb = {
            "pid": self.pid,
            "status": status,
            "cycles": self.cycles,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "running": self.running,
            "uptime_seconds": (datetime.now(timezone.utc) - self.start_time).total_seconds()
        }
        if extra:
            hb.update(extra)
        try:
            with open(HEARTBEAT_FILE, "w") as f:
                json.dump(hb, f, indent=2)
        except Exception:
            pass

    def _load_state(self):
        if STATE_FILE.exists():
            try:
                with open(STATE_FILE, "r") as f:
                    state = json.load(f)
                self.cycles = state.get("cycles", 0)
                self.errors = state.get("errors", [])
                self.last_aibtc_check = state.get("last_aibtc_check")
                self.last_taskmarket_check = state.get("last_taskmarket_check")
                self.last_github_check = state.get("last_github_check")
                self.last_freelance_check = state.get("last_freelance_check")
                self.payment_verified = state.get("payment_verified", False)
            except Exception as e:
                self._log(f"Error loading state: {e}")

    def _save_state(self):
        state = {
            "cycles": self.cycles,
            "errors": self.errors[-50:],
            "last_aibtc_check": self.last_aibtc_check,
            "last_taskmarket_check": self.last_taskmarket_check,
            "last_github_check": self.last_github_check,
            "last_freelance_check": self.last_freelance_check,
            "payment_verified": self.payment_verified,
            "updated": datetime.now(timezone.utc).isoformat()
        }
        try:
            with open(STATE_FILE, "w") as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            self._log(f"Error saving state: {e}")

    def _log(self, message):
        timestamp = datetime.now(timezone.utc).isoformat()
        line = f"[{timestamp}] {message}"
        print(line)
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass

    def _run_script(self, script_name, args=None, retries=None):
        """Run a Python script with retries and backoff. Return (success, output)"""
        script_path = PROJECT_DIR / script_name
        if not script_path.exists():
            return False, f"Script not found: {script_name}"
        
        if retries is None:
            retries = MAX_RETRIES
        
        cmd = [sys.executable, str(script_path)]
        if args:
            cmd.extend(args)
        
        last_error = None
        for attempt in range(retries + 1):
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=PROJECT_DIR)
                if result.returncode == 0:
                    return True, result.stdout + result.stderr
                last_error = f"Exit code {result.returncode}: {result.stdout + result.stderr}"
            except subprocess.TimeoutExpired:
                last_error = f"Timeout running {script_name}"
            except Exception as e:
                last_error = f"Error running {script_name}: {e}"
            
            if attempt < retries:
                backoff = BASE_BACKOFF_SECONDS * (2 ** attempt)
                self._log(f"Attempt {attempt + 1} failed for {script_name}: {last_error}. Retrying in {backoff}s...")
                time.sleep(backoff)
        
        return False, last_error or f"Failed after {retries + 1} attempts"

    def _run_opencode(self, prompt, retries=None):
        """Invoke OpenCode non-interactively with a prompt. Return (success, output)"""
        if retries is None:
            retries = MAX_RETRIES
        
        # Use opencode run with --non-interactive flag if available, or pipe input
        # Try different invocation methods
        methods = [
            ["opencode", "run", "--non-interactive", prompt],
            ["opencode", "run", prompt],
            [sys.executable, "-m", "opencode", "run", "--non-interactive", prompt],
        ]
        
        last_error = None
        for attempt in range(retries + 1):
            for cmd in methods:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300, cwd=PROJECT_DIR)
                    if result.returncode == 0:
                        return True, result.stdout
                    last_error = f"Exit code {result.returncode}: {result.stderr[:500]}"
                except FileNotFoundError:
                    last_error = "opencode command not found"
                except subprocess.TimeoutExpired:
                    last_error = f"Timeout running opencode"
                except Exception as e:
                    last_error = f"Error running opencode: {e}"
            
            if attempt < retries:
                backoff = BASE_BACKOFF_SECONDS * (2 ** attempt)
                self._log(f"OpenCode attempt {attempt + 1} failed: {last_error}. Retrying in {backoff}s...")
                time.sleep(backoff)
        
        return False, last_error or f"OpenCode failed after {retries + 1} attempts"

    def check_stop_file(self):
        if STOP_FILE.exists():
            self._log("STOP file detected, shutting down")
            self.running = False
            return True
        return False

    def check_timeout(self):
        if datetime.now(timezone.utc) >= self.end_time:
            self._log(f"Maximum runtime ({MAX_RUNTIME_HOURS}h) reached")
            self.running = False
            return True
        return False

    def _sleep_with_checks(self, total_seconds):
        """Sleep in small intervals, checking STOP file and timeout each interval"""
        elapsed = 0
        while elapsed < total_seconds and self.running:
            sleep_chunk = min(STOP_CHECK_INTERVAL, total_seconds - elapsed)
            time.sleep(sleep_chunk)
            elapsed += sleep_chunk
            
            if self.check_stop_file():
                break
            if self.check_timeout():
                break
            
            self._write_heartbeat("sleeping", {"sleep_remaining": total_seconds - elapsed})

    def run_aibtc_check(self):
        self._log("Running AIBTC bounty check...")
        success, output = self._run_script("check_now.py")
        self.last_aibtc_check = datetime.now(timezone.utc).isoformat()
        if success:
            self._log("AIBTC check completed")
            if datetime.now(timezone.utc) >= AIBTC_PAYMENT_DEADLINE and not self.payment_verified:
                self.verify_aibtc_payment()
        else:
            self._log(f"AIBTC check failed: {output}")
            self.errors.append({"time": self.last_aibtc_check, "task": "aibtc", "error": output})
        self.task_retries["aibtc"] = 0 if success else self.task_retries.get("aibtc", 0) + 1

    def run_taskmarket_check(self):
        self._log("Running TaskMarket check...")
        success, output = self._run_script("check_now.py", ["--taskmarket"])
        self.last_taskmarket_check = datetime.now(timezone.utc).isoformat()
        if not success:
            self.errors.append({"time": self.last_taskmarket_check, "task": "taskmarket", "error": output})
        self.task_retries["taskmarket"] = 0 if success else self.task_retries.get("taskmarket", 0) + 1

    def run_github_check(self):
        self._log("Running GitHub bounty search...")
        success, output = self._run_script("github_bounty_search.py")
        self.last_github_check = datetime.now(timezone.utc).isoformat()
        if not success:
            self.errors.append({"time": self.last_github_check, "task": "github", "error": output})
        self.task_retries["github"] = 0 if success else self.task_retries.get("github", 0) + 1

    def run_freelance_check(self):
        self._log("Running Freelance platform check...")
        success, output = self._run_script("freelance_check.py")
        self.last_freelance_check = datetime.now(timezone.utc).isoformat()
        if not success:
            self.errors.append({"time": self.last_freelance_check, "task": "freelance", "error": output})
        self.task_retries["freelance"] = 0 if success else self.task_retries.get("freelance", 0) + 1

    def verify_aibtc_payment(self):
        self._log("Verifying AIBTC payment on-chain...")
        success, output = self._run_script("verify_payment.py")
        # Require explicit verification evidence, not just exit code
        if success and ("VERIFIED" in output or "CONFIRMED" in output or "confirmed" in output.lower()):
            self.payment_verified = True
            self._log("AIBTC payment verified on-chain!")
        else:
            self._log(f"Payment verification failed or not yet detected: {output}")

    def run_opportunity_discovery(self):
        self._log("Running opportunity discovery...")
        success, output = self._run_script("discover_opportunities.py")
        if not success:
            self.errors.append({"time": datetime.now(timezone.utc).isoformat(), "task": "discovery", "error": output})

    def run_cycle(self):
        self.cycles += 1
        self._log(f"=== Cycle {self.cycles} started ===")
        self._write_heartbeat("cycle_start", {"cycle": self.cycles})
        
        # Check AIBTC every cycle (15 min)
        self.run_aibtc_check()
        
        # Check TaskMarket every cycle (15 min)
        self.run_taskmarket_check()
        
        # Check GitHub every 2 cycles (30 min)
        if self.cycles % 2 == 0:
            self.run_github_check()
        
        # Check Freelance every 4 cycles (1 hour)
        if self.cycles % 4 == 0:
            self.run_freelance_check()
        
        # Check for new opportunities every 8 cycles (2 hours)
        if self.cycles % 8 == 0:
            self.run_opportunity_discovery()
        
        self._save_state()
        self._write_heartbeat("cycle_complete", {"cycle": self.cycles})
        self._log(f"=== Cycle {self.cycles} completed ===")

    def run(self):
        self._log("Starting main supervisor loop")
        
        # Initial checks
        self.run_aibtc_check()
        self.run_taskmarket_check()
        self.run_github_check()
        self.run_freelance_check()
        
        while self.running:
            if self.check_stop_file():
                break
            if self.check_timeout():
                break
            
            self._sleep_with_checks(CHECK_INTERVAL_SECONDS)
            
            if not self.running:
                break
            
            self.run_cycle()
        
        self._log(f"Supervisor stopped after {self.cycles} cycles, runtime: {datetime.now(timezone.utc) - self.start_time}")
        self._write_heartbeat("stopped", {"final_cycles": self.cycles, "runtime_seconds": (datetime.now(timezone.utc) - self.start_time).total_seconds()})
        self._save_state()
        self._remove_pid()

if __name__ == "__main__":
    supervisor = Supervisor()
    supervisor.run()