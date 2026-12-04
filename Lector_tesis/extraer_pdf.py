"""Prepara narración por página a partir del PDF que se muestra en el visor."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET
from pypdf import PdfReader


def clean(text):
    text = unicodedata.normalize('NFC', text.replace('ı\u0301', 'í'))
    text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return re.sub(r'\s+([.,;:!?])', r'\1', text)


def horizontal_rules(page, height):
    matrix = (1, 0, 0, 1, 0, 0)
    stack, rules, point = [], [], None
    def transform(x, y):
        a, b, c, d, e, f = matrix
        return a*x+c*y+e, b*x+d*y+f
    for values, op in page.get_contents().operations:
        if op == b'q':
            stack.append(matrix)
        elif op == b'Q' and stack:
            matrix = stack.pop()
        elif op == b'cm':
            a, b, c, d, e, f = matrix
            A, B, C, D, E, F = map(float, values)
            matrix = (a*A+c*B, b*A+d*B, a*C+c*D, b*C+d*D, a*E+c*F+e, b*E+d*F+f)
        elif op == b'm':
            point = transform(*map(float, values))
        elif op == b'l':
            end = transform(*map(float, values))
            if point and abs(point[1]-end[1]) < 1 and abs(point[0]-end[0]) > 250:
                rules.append(height-end[1])
            point = end
    return rules


def extract(pdf):
    pdf = Path(pdf)
    fingerprint = hashlib.sha256(pdf.read_bytes()).hexdigest()
    reader = PdfReader(pdf)
    result = subprocess.run(['pdftotext', '-bbox-layout', '-enc', 'UTF-8', str(pdf), '-'],
                            capture_output=True, text=True, check=True)
    xml = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', result.stdout)
    ns = {'h': 'http://www.w3.org/1999/xhtml'}
    documents = ET.fromstring(xml).findall('.//h:page', ns)
    assert len(documents) == len(reader.pages)
    chapters = [{'title': 'Portada y preliminares', 'page': 1}]
    for item in reader.outline:
        if not isinstance(item, list):
            chapters.append({'title': item.title, 'page': reader.get_destination_page_number(item)+1})
    labels = reader.page_labels
    anchors, headings = {}, {}
    for name, destination in reader.named_destinations.items():
        if name.startswith(('figure.', 'table.')) and destination.get('/Top') is not None:
            anchors.setdefault(reader.get_destination_page_number(destination), []).append((destination, name))
        elif name.startswith(('section.', 'subsection.', 'subsubsection.')) and destination.get('/Top') is not None:
            headings.setdefault(reader.get_destination_page_number(destination), []).append((destination, name.split('.', 1)[1]))
    output, warnings = [], []
    for number, (page, doc) in enumerate(zip(reader.pages, documents), 1):
        height = float(doc.attrib['height'])
        positions = sorted((height-float(d['/Top']), name) for d, name in anchors.get(number-1, []))
        heading_positions = [(height-float(d['/Top']), label) for d, label in headings.get(number-1, [])]
        blocks = doc.findall('.//h:block', ns)
        rules = horizontal_rules(page, height) if any(n.startswith('table.') for _, n in positions) else []
        regions = []
        for i, (start, name) in enumerate(positions):
            limit = positions[i+1][0] if i+1 < len(positions) else height-65
            kind = 'Figura' if name.startswith('figure.') else 'Tabla'
            captions = [b for b in blocks if start-2 <= float(b.attrib['yMin']) < limit
                        and re.match(rf'^{kind}\s+(?:[A-Z]\.)?\d', ' '.join(w.text or '' for w in b.findall('.//h:word', ns)))]
            if not captions:
                warnings.append(f'Página {number}: no se pudo delimitar {name}; se conserva su texto extraído.')
                continue
            caption = captions[0]
            end = float(caption.attrib['yMax'])
            if kind == 'Tabla':
                borders = [y for y in rules if end < y < limit]
                if not borders:
                    warnings.append(f'Página {number}: sin borde inferior para {name}.')
                    continue
                end = max(borders)
            regions.append((start-2, end+2))
        citations = []
        for annotation in page.get('/Annots', []):
            annotation = annotation.get_object()
            action = annotation.get('/A', {})
            if hasattr(action, 'get_object'):
                action = action.get_object()
            target = annotation.get('/Dest') or action.get('/D', '')
            if str(target).startswith('cite.') and '/Rect' in annotation:
                x0, y0, x1, y1 = map(float, annotation['/Rect'])
                citations.append((x0, height-y1, x1, height-y0))
        lines = []
        for line in doc.findall('.//h:line', ns):
            y0, y1 = float(line.attrib['yMin']), float(line.attrib['yMax'])
            if y0 < 70 or y1 > height-65 or any(a <= (y0+y1)/2 <= b for a, b in regions):
                continue
            words = []
            for word in line.findall('h:word', ns):
                value = word.text or ''
                x0, wy0, x1, wy1 = (float(word.attrib[k]) for k in ['xMin', 'yMin', 'xMax', 'yMax'])
                if any(min(x1, b)>max(x0, a) and min(wy1, d)>max(wy0, c) for a, c, b, d in citations):
                    value = re.sub(r'\d+', 'CITAOMITIDA', value)
                words.append(value)
            content = ' '.join(words)
            # Solo quitar numeración junto a un destino de sección del PDF;
            # conservar números, listas y mediciones del cuerpo del texto.
            for heading_y, heading_label in heading_positions:
                if abs(y0-heading_y) < 24:
                    content = re.sub(r'^'+re.escape(heading_label)+r'\.?(?:$|\s+)', '', content)
            # Huellas, enlaces y rutas extensas no ayudan a escuchar la explicación.
            content = re.sub(r'\b[a-f0-9]{32,}\b', '[huella en el PDF]', content)
            lines.append((y0, float(line.attrib['xMin']), content))
        text = '\n'.join(x[2] for x in sorted(lines))
        text = re.sub(r'[\[(]\s*CITAOMITIDA(?:[\s,;–—-]*CITAOMITIDA)*\s*[\])]', '', text)
        text = clean(text.replace('CITAOMITIDA', ''))
        if text.startswith('Referencias ') and not any(c['title'] == 'Referencias' for c in chapters):
            chapters.append({'title': 'Referencias', 'page': number})
        chapter = max((c for c in chapters if c['page'] <= number), key=lambda c:c['page'])
        output.append({'number': number, 'label': labels[number-1], 'chapter': chapter['title'],
                       'text': text, 'visuals': len(regions)})
    for page in output:
        page['id'] = hashlib.sha256((fingerprint+'pdf-page-v2'+str(page['number'])+page['text']).encode()).hexdigest()[:20]
    intro = next((c['page'] for c in chapters if c['title'] == 'Introducción'), 1)
    return {'pages': output, 'chapters': chapters, 'defaultPage': intro, 'pdf_sha256': fingerprint,
            'extractionWarnings': warnings,
            'notice': 'La voz sigue el texto de cada página del PDF. Se omiten encabezados, números de página, numeración de secciones, citas enlazadas y pies de figuras y tablas. Los títulos y las cifras del texto se conservan; las figuras y tablas se muestran completas en el visor. Las fórmulas y el código pueden no pronunciarse con exactitud.'}


if __name__ == '__main__':
    print(json.dumps(extract(sys.argv[1]), ensure_ascii=False))
