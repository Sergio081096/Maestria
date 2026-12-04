"""Extrae el texto narrativo para lectura; no modifica la tesis."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def build(python_pdf=Path('/home/sergio/voz-familiar/.venv/bin/python')):
    aux = (ROOT / 'TesisMaestria.aux').read_text()
    refs = dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]+)\}', aux))

    def clean(text):
        text = re.sub(r'(?<!\\)%[^\n]*', '', text)
        text = re.sub(r'\\(?:cite\w*|label)\{[^}]*\}', '', text)
        text = re.sub(r'\\(?:eqref|ref)\{([^}]+)\}', lambda m: refs.get(m[1], 'indicada en el PDF'), text)
        text = re.sub(r'\\(?:href)\{[^}]*\}\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\\(?:url|path)\{[^}]*\}', ' [enlace o ruta en el PDF] ', text)
        # Las expresiones y los bloques técnicos se consultan en su representación original.
        text = re.sub(r'\$\$.*?\$\$|\\\[.*?\\\]', ' [Fórmula: consulta el PDF.] ', text, flags=re.S)
        def inline_math(match):
            expression = match[1].strip()
            if re.fullmatch(r'[A-Za-z]|\\mathcal\{[A-Za-z]\}', expression):
                return expression.replace('\\mathcal', '').replace('{', '').replace('}', '')
            if not re.search(r'[A-Za-z_^]', expression):
                return expression.replace('{,}', ',').replace('\\,', ' ')
            return ' [Expresión matemática: consulta el PDF.] '
        text = re.sub(r'(?<!\\)\$([^$]+)(?<!\\)\$', inline_math, text)
        text = re.sub(r'\\\((.*?)\\\)', inline_math, text, flags=re.S)
        text = text.replace('\\%', '%').replace('\\_', '_').replace('\\&', '&').replace('\\$', '$')
        text = text.replace('\\,', '').replace('\\;', ' ').replace('\\!', '')
        text = re.sub(r'\\(?:textbf|textit|texttt|textrm|textsf|emph|mbox|text|enquote)\{([^{}]*)\}', r'\1', text)
        text = re.sub(r'\\(?:begin|end)\{(?:itemize|enumerate|quote|quotation|center|minipage)\}(?:\{[^}]*\})?', '', text)
        text = re.sub(r'\\(?:allowbreak|noindent|centering|small|scriptsize|footnotesize|medskip|bigskip|par)\b', '', text)
        text = re.sub(r'\\item(?:\[[^]]*\])?', '\n\n', text)
        text = re.sub(r'\\[A-Za-z]+\*?(?:\[[^]]*\])?', '', text)
        text = text.replace('\\', ' ').replace('{', '').replace('}', '').replace('~', ' ').replace('--', '–')
        text = re.sub(r'\s+', ' ', text).strip()
        return re.sub(r'\s+([.,;:!?])', r'\1', text)

    sections = []
    sources = {}
    for number, path in enumerate(sorted(ROOT.glob('Ch0[1-9]_*.tex')), 1):
        raw = path.read_text()
        sources[path.name] = hashlib.sha256(raw.encode()).hexdigest()
        raw = re.sub(r'(?<!\\)%[^\n]*', '', raw)
        chapter = clean(re.search(r'\\chapter\{([^}]+)\}', raw)[1])
        raw = re.sub(r'\\chapter\{[^}]+\}', '', raw, count=1)
        # No leer código o filas de tablas como si fueran prosa.
        for env in ['figure', 'table', 'verbatim', 'algorithm', 'equation', 'align']:
            def replace(m, kind=env):
                block = m[0]
                label = re.search(r'\\label\{([^}]+)\}', block)
                ident = refs.get(label[1], '') if label else ''
                name = {'figure': 'Figura', 'table': 'Tabla', 'verbatim': 'Bloque de código o ejemplo',
                        'algorithm': 'Algoritmo', 'equation': 'Ecuación', 'align': 'Ecuaciones'}[kind]
                # El pie se conserva en el PDF; extraer llaves anidadas con regex lo truncaría.
                return '\n\n' + name + (' ' + ident if ident else '') + ': consulta este elemento en el PDF.\n\n'
            raw = re.sub(r'\\begin\{' + env + r'\*?\}.*?\\end\{' + env + r'\*?\}', replace, raw, flags=re.S)
        chunks = re.split(r'\\(?:subsubsection|subsection|section)\*?\{([^}]+)\}', raw)
        pairs = [('Apertura', chunks[0])] + list(zip(chunks[1::2], chunks[2::2]))
        for title, body in pairs:
            paragraphs = []
            for part in re.split(r'\n\s*\n|(?=\\item\b)', body):
                text = clean(part)
                if not text or not re.search(r'[A-Za-zÁÉÍÓÚáéíóúñÑ]{3}', text):
                    continue
                pid = hashlib.sha256((path.name + title + text).encode()).hexdigest()[:20]
                paragraphs.append({'id': pid, 'text': text})
            if paragraphs:
                sections.append({'chapter': number, 'chapterTitle': chapter, 'title': clean(title),
                                 'source': path.name, 'paragraphs': paragraphs})
    assert len(sources) == 9 and sections
    result = subprocess.run([str(python_pdf), str(HERE / 'extraer_pdf.py'), str(ROOT / 'TesisMaestria.pdf')],
                            capture_output=True, text=True, check=True, timeout=60)
    data = json.loads(result.stdout)
    # Solo se usa este mapa para trasladar el avance anterior al capítulo correspondiente.
    data['legacySections'] = [{'chapterTitle': s['chapterTitle']} for s in sections]
    data['sources'] = sources
    serialized = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    html = (HERE / 'plantilla.html').read_text().replace('__DATA__', serialized)
    (HERE / 'lector.html').write_text(html)
    return data


if __name__ == '__main__':
    data = build()
    print(f'{len(data["pages"])} páginas preparadas; PDF intacto.')
