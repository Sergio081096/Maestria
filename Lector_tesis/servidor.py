#!/usr/bin/env python3
"""Lector local con voz española y caché temporal de audio."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from preparar import HERE, ROOT, build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--puerto', type=int, default=8765)
    parser.add_argument('--python-voz', type=Path, default=Path('/home/sergio/voz-familiar/.venv/bin/python'),
                        help='Python del entorno que contiene edge-tts para Andrea.')
    args = parser.parse_args()
    if not args.python_voz.is_file():
        print('Aviso: no se encuentra el entorno de Andrea; usa la voz local o indica --python-voz.', flush=True)
    data = build(args.python_voz)
    paragraphs = {p['id']: p['text'] for p in data['pages']}
    cache = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'lector-tesis' / 'audio-v2'
    cache.mkdir(parents=True, exist_ok=True)
    audio_locks = {(page_id, ext): threading.Lock()
                   for page_id in paragraphs for ext in ('mp3', 'wav')}
    render_lock = threading.Lock()
    pdf_cache = cache.parent / ('pdf-' + data['pdf_sha256'][:20])
    pdf_cache.mkdir(parents=True, exist_ok=True)
    pdf = pdf_cache / 'tesis.pdf'
    content = (ROOT / 'TesisMaestria.pdf').read_bytes()
    if hashlib.sha256(content).hexdigest() != data['pdf_sha256']:
        raise RuntimeError('El PDF cambió durante la preparación; reinicia el lector.')
    if not pdf.exists():
        pdf.write_bytes(content)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *values):
            pass

        def send(self, body, content_type, code=200):
            total = len(body)
            ranged = content_type in {'application/pdf', 'audio/mpeg', 'audio/wav'} and code == 200
            bounds = None
            if ranged and self.headers.get('Range'):
                match = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers['Range'])
                if match and (match[1] or match[2]):
                    if match[1]:
                        start, end = int(match[1]), min(int(match[2]) if match[2] else total-1, total-1)
                    else:
                        start, end = max(0, total-int(match[2])), total-1
                    if start <= end and start < total:
                        bounds = (start, end)
                if bounds is None:
                    self.send_response(416)
                    self.send_header('Content-Range', f'bytes */{total}')
                    self.send_header('Content-Length', '0')
                    self.end_headers()
                    return
                body = body[bounds[0]:bounds[1]+1]
                code = 206
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            if ranged:
                self.send_header('Accept-Ranges', 'bytes')
            if bounds:
                self.send_header('Content-Range', f'bytes {bounds[0]}-{bounds[1]}/{total}')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            host = self.headers.get('Host', '')
            if host not in {f'127.0.0.1:{args.puerto}', f'localhost:{args.puerto}'}:
                return self.send(b'Host no permitido', 'text/plain', 403)
            if self.path in ['/', '/lector.html']:
                return self.send((HERE / 'lector.html').read_bytes(), 'text/html; charset=utf-8')
            if self.path == '/salud':
                return self.send(json.dumps({'servicio': 'lector-tesis', 'pid': os.getpid(), 'paginas': len(data['pages']),
                                             'pdf_sha256': data['pdf_sha256']}).encode(), 'application/json')
            if self.path == '/tesis.pdf':
                return self.send(pdf.read_bytes(), 'application/pdf')
            page_match = re.fullmatch(r'/pagina/(\d+)\.(png|pdf)', self.path)
            if page_match and 1 <= int(page_match[1]) <= len(data['pages']):
                number = int(page_match[1])
                ext = page_match[2]
                target = pdf_cache / f'pagina-{number}.{ext}'
                try:
                    with render_lock:
                        if not target.exists():
                            if ext == 'png':
                                command = ['pdftoppm', '-f', str(number), '-l', str(number), '-r', '140',
                                           '-singlefile', '-png', str(pdf), str(target.with_suffix(''))]
                            else:
                                command = ['pdfseparate', '-f', str(number), '-l', str(number), str(pdf),
                                           str(pdf_cache / 'pagina-%d.pdf')]
                            subprocess.run(command, check=True, capture_output=True, timeout=30)
                    return self.send(target.read_bytes(), 'image/png' if ext == 'png' else 'application/pdf')
                except (OSError, subprocess.SubprocessError):
                    target.unlink(missing_ok=True)
                    return self.send(b'No se pudo mostrar esta pagina.', 'text/plain', 500)
            match = re.fullmatch(r'/audio/([a-f0-9]{20})\.(wav|mp3)', self.path)
            if match and match[1] in paragraphs:
                voice = 'andrea' if match[2] == 'mp3' else 'local'
                target = cache / (match[1] + '-' + voice + '.' + match[2])
                partial = target.with_name(target.stem + '.parcial.' + match[2])
                try:
                    # Una precarga no debe bloquear otra página o voz.
                    # Dos solicitudes del mismo audio comparten la generación.
                    with audio_locks[(match[1], match[2])]:
                        if not target.is_file() or not target.stat().st_size:
                            text = paragraphs[match[1]]
                            text = re.sub(r'\bGPT\b', 'ge pe te', text)
                            text = re.sub(r'\bCLIPS\b', 'clips', text)
                            text = re.sub(r'\bQwen\b', 'Cuen', text)
                            if voice == 'andrea':
                                code = ('import asyncio,sys,edge_tts; '
                                        'asyncio.run(edge_tts.Communicate(sys.stdin.read(), '
                                        '"es-EC-AndreaNeural").save(sys.argv[1]))')
                                command = [str(args.python_voz), '-c', code, str(partial)]
                            else:
                                if not shutil.which('espeak-ng'):
                                    raise RuntimeError('No se encuentra espeak-ng.')
                                command = ['espeak-ng', '-v', 'es-419', '-s', '155', '-w', str(partial), '--stdin']
                            result = subprocess.run(command, input=text, text=True, capture_output=True, timeout=55)
                            if result.returncode or not partial.exists() or not partial.stat().st_size:
                                raise RuntimeError('No se pudo generar la voz seleccionada.')
                            partial.replace(target)
                    return self.send(target.read_bytes(), 'audio/mpeg' if voice == 'andrea' else 'audio/wav')
                except (OSError, RuntimeError, subprocess.TimeoutExpired):
                    partial.unlink(missing_ok=True)
                    return self.send(b'No se pudo generar el audio. Para Andrea comprueba internet y el entorno edge-tts; puedes elegir la voz local.', 'text/plain', 500)
            self.send(b'No encontrado', 'text/plain', 404)

    server = ThreadingHTTPServer(('127.0.0.1', args.puerto), Handler)
    print(f'Lector disponible en http://127.0.0.1:{args.puerto}\nDetener: Ctrl+C. Reiniciar: vuelve a ejecutar este comando.\nAudios conservados en: {cache}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
