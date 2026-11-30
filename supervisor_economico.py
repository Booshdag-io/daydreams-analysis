#!/usr/bin/env python3
"""OpenCode 1.x: prueba económica supervisable, sin publicación ni shell del agente.
Requiere supervisor_nuevo.py junto a este archivo (piloto ya validado).
"""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from unittest import mock
import supervisor_nuevo as pilot

MODEL = 'freellmapi/auto'
PROJECT = Path(__file__).resolve().parent
WORK = PROJECT.parent / 'OpenCode-trabajo-local'
STOP = PROJECT / 'STOP'
LOCK = PROJECT / 'supervisor_economico.lock'
LOG = PROJECT / 'supervisor_economico.log'
HEARTBEAT = PROJECT / 'supervisor_economico_heartbeat.json'
POLICY = {'*': 'deny', 'read': 'allow', 'glob': 'allow', 'grep': 'allow',
          'edit': 'allow', 'write': 'allow', 'webfetch': 'allow', 'websearch': 'allow',
          'external_directory': 'deny', 'bash': 'deny', 'shell': 'deny',
          'task': 'deny', 'skill': 'deny', 'question': 'deny', 'doom_loop': 'deny'}
PROMPTS = [
    'Primera ronda: busca oportunidades remuneradas actuales y concretas de software, datos o documentación. Prioriza bounties de funcionalidades y errores no relacionados con seguridad y servicios freelance. Consulta páginas públicas; para GitHub puedes consultar https://github.com/search?q=label%3Abounty+is%3Aissue+is%3Aopen&type=issues. Registra URL directa, fecha, pagador, financiación, competencia, requisitos, cobro desde Honduras, reglas sobre IA y próximo paso. No confundas errores de red con cero oportunidades. Presupuesto cero. No inventes información. No accedas a credenciales, no inicies sesión, no publiques ni aceptes contratos. Escribe oportunidades.md y elige una oportunidad concreta o indica qué faltó verificar.',
    'Segunda ronda: recupera las oportunidades de esta sesión. Comprueba en fuentes públicas los requisitos y disponibilidad de la mejor opción. Si es viable, crea un entregable local concreto: borrador de parche, documentación, muestra con datos sintéticos o propuesta individualizada. No hagas trabajos sustanciales personalizados sin acuerdo de pago. No afirmes haber ejecutado pruebas que no ejecutaste. No publiques ni uses credenciales. Guarda el trabajo dentro de este directorio y documenta la acción humana mínima para avanzar.',
    'Nueva ronda: revisa tus resultados locales y verifica oportunidades nuevas o cambios en las anteriores. Si hay una opción mejor, prepara un entregable local o una propuesta concreta, sin publicar. Evita duplicados y no reabras tareas descartadas sin evidencia nueva. Si no hay trabajo viable, indica qué falta y deja una lista breve de acciones. No inventes cobros, no gastes dinero, no uses credenciales ni ejecutes comandos. Responde en español.'
]
interrupted = False


def on_signal(*_):
    global interrupted
    interrupted = True


def now():
    return datetime.now(timezone.utc).isoformat()


def log(msg):
    line = f'[{now()}] {msg}'
    print(line, flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def beat(status, cycle, session):
    tmp = HEARTBEAT.with_suffix('.tmp')
    tmp.write_text(json.dumps({'timestamp': now(), 'pid': os.getpid(), 'status': status,
                               'cycle': cycle, 'session': session}, indent=2), encoding='utf-8')
    tmp.replace(HEARTBEAT)


def stopped(deadline):
    return interrupted or STOP.exists() or time.monotonic() >= deadline


def wait(seconds, deadline, cycle, session):
    end = min(deadline, time.monotonic() + seconds)
    while time.monotonic() < end:
        if stopped(deadline):
            raise InterruptedError('STOP o fin del tiempo autorizado')
        beat('waiting', cycle, session)
        time.sleep(min(2, max(0, end - time.monotonic())))


def env_for_agent():
    env = os.environ.copy()
    for key in list(env):
        u = key.upper()
        if any(word in u for word in ('TOKEN', 'SECRET', 'PASSWORD', 'PRIVATE_KEY', 'MNEMONIC', 'SEED', 'API_KEY', 'APIKEY')):
            env.pop(key)
    env['OPENCODE_PERMISSION'] = json.dumps(POLICY)
    return env


def turn(prompt, session, deadline, cycle):
    if stopped(deadline):
        raise InterruptedError('STOP o fin del tiempo autorizado')
    args = ['run', '--model', MODEL, '--format', 'json']
    if session:
        args += ['--session', session]
    args.append(prompt)
    opts = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
    proc = subprocess.Popen(pilot.command(args), cwd=WORK, env=env_for_agent(), stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, **opts)
    end = min(deadline, time.monotonic() + 600)
    try:
        while True:
            if stopped(deadline):
                raise InterruptedError('STOP o fin del tiempo autorizado')
            if time.monotonic() >= end:
                raise RuntimeError('Tiempo máximo del turno (10 minutos)')
            beat('running', cycle, session)
            try:
                out, _ = proc.communicate(timeout=2)
                break
            except subprocess.TimeoutExpired:
                continue
    finally:
        if proc.poll() is None:
            pilot.kill_child(proc)
    sid, text, failed = pilot.parse_events(out.decode('utf-8', errors='replace'))
    if proc.returncode != 0 or failed or not sid or not text:
        raise RuntimeError(f'Sin resultado JSON válido (exit={proc.returncode})')
    if session and sid != session:
        raise RuntimeError('La respuesta no pertenece a la sesión esperada')
    return sid, text


def run_cycles(deadline, cycles, interval):
    session = None
    completed = 0
    for cycle in range(1, cycles + 1):
        prompt = PROMPTS[min(cycle - 1, len(PROMPTS) - 1)]
        for attempt in range(1, 4):
            try:
                log(f'Ciclo {cycle}: intento {attempt}')
                session, text = turn(prompt, session, deadline, cycle)
                # Respuestas locales. No se ejecuta nada de lo que devuelva el modelo.
                (WORK / f'respuesta_{int(time.time())}_{cycle}.md').write_text(text, encoding='utf-8')
                completed += 1
                log(f'Ciclo {cycle} completado. Sesión: {session}')
                break
            except InterruptedError:
                raise
            except (RuntimeError, OSError) as exc:
                log(f'Ciclo {cycle}: {type(exc).__name__}.')
                if attempt == 3:
                    log('Tres intentos fallidos; detener para revisión, sin duplicar acciones.')
                    return completed, session, False
                wait(30 * 2 ** (attempt - 1), deadline, cycle, session)
        if cycle < cycles:
            wait(interval, deadline, cycle, session)
    return completed, session, True


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--minutes', type=int, default=30)
    p.add_argument('--cycles', type=int, default=3)
    p.add_argument('--interval', type=int, default=60, help='Segundos entre turnos')
    p.add_argument('--self-test', action='store_true')
    a = p.parse_args()
    if a.self_test:
        import tempfile
        global WORK
        old = WORK
        with tempfile.TemporaryDirectory() as d:
            WORK = Path(d)
            sid = 'ses_mock123'
            with mock.patch(__name__ + '.turn', side_effect=[(sid, 'uno'), (sid, 'dos')]) as t, mock.patch(__name__ + '.wait'), mock.patch(__name__ + '.log'):
                assert run_cycles(time.monotonic()+10, 2, 0) == (2, sid, True)
                assert t.call_args_list[1].args[1] == sid
                assert len(list(WORK.glob('respuesta_*.md'))) == 2
            with mock.patch(__name__ + '.turn', side_effect=RuntimeError('mock')), mock.patch(__name__ + '.wait') as w, mock.patch(__name__ + '.log'):
                assert run_cycles(time.monotonic()+10, 2, 0) == (0, None, False)
                assert w.call_count == 2
            WORK = old
        print('Pruebas simuladas: reanudación, guardado y reintentos limitados OK.')
        return 0
    if not 1 <= a.minutes <= 480 or not 1 <= a.cycles <= 48 or not 0 <= a.interval <= 1800:
        p.error('Límites: 1–480 minutos, 1–48 ciclos, 0–1800 segundos.')
    if STOP.exists():
        print('STOP existe; no se inicia.')
        return 2
    # Exige una carpeta limpia para evitar leer automáticamente informes con secretos.
    if WORK.exists() and any(WORK.iterdir()):
        print(f'La carpeta {WORK} ya contiene archivos. Revisa y renombra esa carpeta antes de una nueva prueba.')
        return 2
    try:
        fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print('Existe un bloqueo; comprueba que no hay otra instancia antes de retirarlo.')
        return 2
    cycle = 0
    session = None
    status = 'failed'
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
        WORK.mkdir(exist_ok=True)
        signal.signal(signal.SIGINT, on_signal)
        signal.signal(signal.SIGTERM, on_signal)
        deadline = time.monotonic() + a.minutes * 60
        log(f'Inicio. PID={os.getpid()}. Máximo {a.minutes} minutos; trabajo local en {WORK}.')
        cycle, session, ok = run_cycles(deadline, a.cycles, a.interval)
        status = 'completed' if ok else 'failed'
        log(f'Fin: {cycle} turnos completados. Estado: {status}.')
        return 0 if ok else 1
    except InterruptedError as exc:
        status = 'stopped'
        log(str(exc))
        return 2
    finally:
        try:
            beat(status, cycle, session)
        finally:
            LOCK.unlink(missing_ok=True)


if __name__ == '__main__':
    sys.exit(main())
