#!/usr/bin/env python3
"""Supervisor OpenCode: piloto de continuidad, sin escrituras remotas.
Ejecutar desde el proyecto. Sin dependencias externas.
Por defecto hace dos turnos inocuos en una nueva sesión y termina.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path.cwd()
STOP = ROOT / 'STOP'
LOCK = ROOT / 'supervisor_nuevo.lock'
LOG = ROOT / 'supervisor_nuevo.log'
HEARTBEAT = ROOT / 'supervisor_nuevo_heartbeat.json'
MODEL = 'freellmapi/auto'
interrupted = False


def now():
    return datetime.now(timezone.utc).isoformat()


def log(message):
    line = f'[{now()}] {message}'
    print(line, flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def beat(state, cycle, session=None):
    tmp = HEARTBEAT.with_suffix('.tmp')
    tmp.write_text(json.dumps({'timestamp': now(), 'pid': os.getpid(),
        'state': state, 'cycle': cycle, 'session': session}, indent=2), encoding='utf-8')
    tmp.replace(HEARTBEAT)


def on_signal(*_):
    global interrupted
    interrupted = True


def stopped(deadline):
    return interrupted or STOP.exists() or time.monotonic() >= deadline


def command(args):
    # PowerShell resuelve opencode.exe, .cmd o .ps1 como en la prueba manual.
    if os.name == 'nt':
        quote = lambda s: "'" + str(s).replace("'", "''") + "'"
        source = "$ErrorActionPreference='Stop'; & opencode " + ' '.join(map(quote, args)) + '; exit $LASTEXITCODE'
        encoded = base64.b64encode(source.encode('utf-16-le')).decode('ascii')
        return ['powershell.exe', '-NoProfile', '-NonInteractive', '-EncodedCommand', encoded]
    return ['opencode', *args]


def kill_child(proc):
    if proc.poll() is not None:
        return
    if os.name == 'nt':
        subprocess.run(['taskkill.exe', '/PID', str(proc.pid), '/T', '/F'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if proc.poll() is None:
        proc.kill()
    proc.communicate(timeout=15)


def parse_events(output):
    session = None
    texts = []
    failed = False
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, TypeError):
            continue
        if not isinstance(event, dict):
            continue
        part = event.get('part') or {}
        if not isinstance(part, dict):
            part = {}
        sid = event.get('sessionID') or part.get('sessionID')
        if isinstance(sid, str) and re.fullmatch(r'ses_[A-Za-z0-9_-]+', sid):
            session = session or sid
            if session != sid:
                failed = True
        if event.get('type') == 'error' or event.get('error'):
            failed = True
        if event.get('type') == 'text' and isinstance(part.get('text'), str):
            texts.append(part['text'])
    return session, '\n'.join(texts).strip(), failed


def turn(prompt, session, deadline, cycle):
    if stopped(deadline):
        raise InterruptedError('STOP o límite de tiempo')
    args = ['run', '--model', MODEL, '--format', 'json']
    if session:
        args.extend(['--session', session])
    args.append(prompt)
    # Restricción adicional para el piloto inocuo. No es un sandbox de Windows.
    env = os.environ.copy()
    env['OPENCODE_PERMISSION'] = json.dumps({'*': 'deny'})
    for key in list(env):
        if key.upper() in {'GH_TOKEN', 'GITHUB_TOKEN'}:
            env.pop(key)
    opts = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
    proc = subprocess.Popen(command(args), cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, **opts)
    end = min(deadline, time.monotonic() + 180)
    try:
        while True:
            if stopped(end):
                raise InterruptedError('STOP o tiempo máximo del turno')
            beat('running', cycle, session)
            try:
                out, _err = proc.communicate(timeout=2)
                break
            except subprocess.TimeoutExpired:
                continue
    finally:
        if proc.poll() is None:
            kill_child(proc)
    sid, text, failed = parse_events(out.decode('utf-8', errors='replace'))
    if proc.returncode != 0 or failed or not sid or not text:
        # No volcar la salida sin filtrar: podría incluir información privada.
        raise RuntimeError(f'CLI sin resultado JSON válido o con error (exit={proc.returncode}).')
    if session and sid != session:
        raise RuntimeError('La respuesta no pertenece a la sesión esperada.')
    return sid, text


def wait(seconds, deadline, cycle, session):
    end = min(deadline, time.monotonic() + seconds)
    while time.monotonic() < end:
        if stopped(deadline):
            raise InterruptedError('STOP o límite de tiempo')
        beat('waiting', cycle, session)
        time.sleep(min(1, max(0, end - time.monotonic())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true', help='Prueba el analizador sin llamar a IA')
    args = parser.parse_args()
    if args.self_test:
        event = {'type': 'text', 'sessionID': 'ses_test123', 'part': {'text': 'OK'}}
        assert parse_events(json.dumps(event)) == ('ses_test123', 'OK', False)
        assert parse_events('{"type":"error"}')[2]
        assert parse_events('garbage') == (None, '', False)
        assert parse_events(json.dumps(event)+'\n'+json.dumps({**event,'sessionID':'ses_other'}))[2]
        print('Pruebas locales del analizador: OK (4/4)')
        return 0
    if STOP.exists():
        print('STOP existe: no iniciar. Revisa por qué se creó antes de retirarlo.')
        return 2
    try:
        fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print('Ya existe supervisor_nuevo.lock. No iniciar otra instancia. Verifica su PID.')
        return 2
    session = None
    cycle = 0
    outcome = 'failed'
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
        signal.signal(signal.SIGINT, on_signal)
        signal.signal(signal.SIGTERM, on_signal)
        deadline = time.monotonic() + 420
        nonce = 'OC-PILOTO-' + secrets.token_hex(6).upper()
        log('Piloto iniciado: dos turnos, máximo siete minutos, sin tareas económicas.')
        cycle = 1
        session, reply = turn('Sin herramientas ni archivos. Responde solo con este código exacto: '+nonce, None, deadline, cycle)
        if reply != nonce:
            raise RuntimeError('El primer turno no devolvió el código esperado.')
        log(f'Ciclo 1 OK. Sesión: {session}')
        wait(5, deadline, cycle, session)
        cycle = 2
        _, reply = turn('Sin herramientas ni archivos. Repite exactamente el código de tu respuesta anterior.', session, deadline, cycle)
        if reply != nonce:
            raise RuntimeError('El segundo turno no recuperó el código esperado.')
        log('Ciclo 2 OK. Reanudación de la misma sesión verificada.')
        outcome = 'passed'
        log('PILOTO EXITOSO: 2/2 turnos automáticos, sin intervención.')
        return 0
    except InterruptedError as exc:
        outcome = 'stopped'
        log(str(exc))
        return 2
    except Exception as exc:
        log(f'Piloto no superado: {type(exc).__name__}: {exc}')
        return 1
    finally:
        try:
            beat(outcome, cycle, session)
        finally:
            LOCK.unlink(missing_ok=True)


if __name__ == '__main__':
    sys.exit(main())
