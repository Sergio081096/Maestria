#!/usr/bin/env python3
"""Inicia, consulta o detiene únicamente el servidor de este lector."""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'lector-tesis'
STATE = CACHE / 'servidor.json'


def running():
    try:
        state = json.loads(STATE.read_text())
        cmd = Path(f'/proc/{state["pid"]}/cmdline').read_bytes().split(b'\0')
        if str(HERE / 'servidor.py').encode() not in cmd:
            return None
        return state
    except (OSError, ValueError, KeyError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('accion', choices=['iniciar', 'detener', 'estado'])
    parser.add_argument('--puerto', type=int, default=8765)
    args = parser.parse_args()
    state = running()
    if args.accion == 'estado':
        print(f'Activo: http://127.0.0.1:{state["puerto"]} (PID {state["pid"]})' if state else 'Detenido.')
        return
    if args.accion == 'detener':
        if state:
            os.kill(state['pid'], signal.SIGTERM)
            for _ in range(30):
                if not running():
                    break
                time.sleep(.1)
            STATE.unlink(missing_ok=True)
        print('Servidor detenido. El avance y los audios guardados se conservan.')
        return
    if state:
        print(f'Ya está activo: http://127.0.0.1:{state["puerto"]}')
        return
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(('127.0.0.1', args.puerto))
        except OSError:
            parser.error('El puerto está ocupado por otro proceso. Detén su terminal o utiliza --puerto 8766.')
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / 'servidor.log').open('ab') as log:
        child = subprocess.Popen([sys.executable, str(HERE / 'servidor.py'), '--puerto', str(args.puerto)],
                                 stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    state = {'pid': child.pid, 'puerto': args.puerto}
    STATE.write_text(json.dumps(state))
    for _ in range(150):
        if child.poll() is not None:
            STATE.unlink(missing_ok=True)
            parser.error(f'No se pudo iniciar. Consulta {CACHE / "servidor.log"}')
        try:
            import urllib.request
            with urllib.request.urlopen(f'http://127.0.0.1:{args.puerto}/salud', timeout=.3) as response:
                if json.load(response).get('pid') == child.pid:
                    print(f'Activo: http://127.0.0.1:{args.puerto}\nPara detener: python3 {HERE / "control.py"} detener')
                    return
        except (OSError, ValueError):
            time.sleep(.1)
    print(f'El proceso inició; comprueba su estado. Registro: {CACHE / "servidor.log"}')


if __name__ == '__main__':
    main()
