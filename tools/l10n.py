"""Offline, deterministic localization pipeline. Python 3.11+, standard library only."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unescape(value):
    decoded, i = '', 0
    while i < len(value):
        char = value[i]; i += 1
        if char != '\\': decoded += char; continue
        if i == len(value): raise ValueError('Dangling escape')
        token = value[i]; i += 1
        if token == 'u':
            digits = value[i:i+4]
            if not re.fullmatch('[0-9a-fA-F]{4}', digits): raise ValueError('Invalid Unicode escape')
            decoded += chr(int(digits, 16)); i += 4
        else: decoded += {'t': '\t', 'r': '\r', 'n': '\n', 'f': '\f'}.get(token, token)
    return decoded.encode('utf-16-le', errors='surrogatepass').decode('utf-16-le', errors='surrogatepass')


def properties(text):
    """Java properties syntax, including continuations and escaped separators."""
    result, duplicates, pending, continuing = {}, [], '', False
    for physical in text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
        if not continuing and physical.lstrip(' \t\f').startswith(('#', '!')): continue
        line = pending + (physical.lstrip(' \t\f') if continuing else physical)
        trailing = len(line) - len(line.rstrip('\\'))
        if trailing % 2:
            pending = line[:-1]
            continuing = True
            continue
        pending = ''
        continuing = False
        line = line.lstrip(' \t\f')
        if not line or line[0] in '#!':
            continue
        match = re.match(r'((?:\\.|[^\\:=\s])*)(.*)', line)
        key, tail = match.groups()
        tail = tail.lstrip(' \t\f')
        if tail.startswith(('=', ':')):
            tail = tail[1:]
        key, value = unescape(key), unescape(tail.lstrip(' \t\f'))
        if key in result:
            duplicates.append(key)
        result[key] = value
    if continuing:
        raise ValueError('Unterminated continuation')
    return result, duplicates


def version():
    value = properties((ROOT / 'gradle.properties').read_text(encoding='utf-8'))[0]['pluginVersion']
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-[a-zA-Z0-9.]+)?', value): raise ValueError('Invalid release version')
    return value


def escape(value, key=False):
    out = ''
    for i, char in enumerate(value):
        if char == '\\': out += '\\\\'
        elif char == '\n': out += '\\n'
        elif char == '\r': out += '\\r'
        elif char == '\t': out += '\\t'
        elif char in '=:# !' and (key or i == 0): out += '\\' + char
        elif ord(char) > 127:
            for j in range(0, len(char.encode('utf-16-be')), 2):
                out += '\\u' + char.encode('utf-16-be')[j:j+2].hex()
        else: out += char
    return out


def write_properties(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('# Independent pt-BR translations; see NOTICE and review ledger.\n' +
                    ''.join(f'{escape(k, True)}={escape(v)}\n' for k, v in sorted(values.items())), encoding='ascii')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')


def decode(data):
    try: return data.decode('utf-8-sig')
    except UnicodeDecodeError: return data.decode('iso-8859-1')


def extract(ide, output):
    ide = Path(ide)
    records, errors, jars = {}, [], 0
    for jar in sorted(ide.rglob('*.jar')):
        jars += 1
        if any(part.startswith('localization-') for part in jar.relative_to(ide).parts): continue
        try:
            with zipfile.ZipFile(jar) as archive:
                for name in sorted(archive.namelist()):
                    if not name.endswith('.properties') or not (name.startswith('messages/') or '/messages/' in name): continue
                    if name.startswith(('localization/', 'META-INF/')) or re.search(r'_(?:[a-z]{2})(?:_[A-Z]{2})?\.properties$', name): continue
                    raw = archive.read(name)
                    try: values, duplicates = properties(decode(raw))
                    except ValueError as e:
                        errors.append({'jar': str(jar.relative_to(ide)), 'path': name, 'error': str(e)})
                        continue
                    entry = records.setdefault(name, {'variants': []})
                    entry['variants'].append({'jar': jar.relative_to(ide).as_posix(), 'sha256': digest(raw), 'values': values, 'duplicates': duplicates})
        except zipfile.BadZipFile:
            errors.append({'jar': str(jar.relative_to(ide)), 'error': 'Bad ZIP'})
    result = {'product': load(ide / 'product-info.json'), 'jars_examined': jars, 'bundles': records, 'errors': errors}
    save(output, result)
    print(json.dumps({'jars': jars, 'bundles': len(records), 'errors': len(errors)}))


def originals(catalog):
    """Only unambiguous keys. Same path in different JARs may mean different messages."""
    out, conflicts = {}, []
    for path, record in catalog['bundles'].items():
        candidates = defaultdict(set)
        for variant in record['variants']:
            for key, value in variant['values'].items(): candidates[key].add(value)
        out[path] = {}
        for key, values in candidates.items():
            if len(values) == 1: out[path][key] = next(iter(values))
            else: conflicts.append([path, key])
    return out, conflicts


def format_tokens(value):
    # Conservative: keep all numeric brace arguments, nested choice arguments and printf tokens.
    return Counter(re.findall(r'%[A-Za-z_][A-Za-z_0-9]*%|(?<=[0-9}])%(?=$|[\s.,;:)])|\{\d+(?:\s*,\s*[a-zA-Z]+)?|%(?:\d+\$)?[-#+ 0,(]*\d*(?:\.\d+)?[a-zA-Z%]|\$\{[^}]+\}|</?\w+[^>]*>|&(?:#\d+|#x[\da-fA-F]+|\w+);|#(?:ref|loc|end)\b|`[^`]+`', value))


def message_format(value):
    """Collect active MessageFormat argument styles and choice selectors.

    Apostrophe escaping follows java.text.MessageFormat. This is conservative,
    not a complete ICU grammar; unsupported source patterns remain flagged.
    """
    signatures = []
    def scan(text):
        i, quoted = 0, False
        while i < len(text):
            if text[i] == "'":
                if i+1 < len(text) and text[i+1] == "'": i += 2; continue
                quoted = not quoted; i += 1; continue
            if text[i] != '{' or quoted: i += 1; continue
            start, depth, inner_quote = i+1, 1, False
            i += 1
            while i < len(text) and depth:
                if text[i] == "'":
                    if i+1 < len(text) and text[i+1] == "'": i += 2; continue
                    inner_quote = not inner_quote
                elif not inner_quote:
                    if text[i] == '{': depth += 1
                    elif text[i] == '}': depth -= 1
                i += 1
            if depth: raise ValueError('Unbalanced MessageFormat argument')
            body = text[start:i-1]
            parts = body.split(',', 2)
            if not parts[0].strip().isdigit(): raise ValueError('Non-numeric MessageFormat argument')
            index = int(parts[0].strip())
            kind = parts[1].strip() if len(parts)>1 else ''
            style = parts[2].strip() if len(parts)>2 else ''
            if kind == 'choice':
                # Split only at top level; nested choice alternatives belong to the nested argument.
                alternatives, chunk, nesting = [], '', 0
                for char in style:
                    if char == '{': nesting += 1
                    elif char == '}': nesting -= 1
                    if char == '|' and nesting == 0: alternatives.append(chunk); chunk = ''
                    else: chunk += char
                alternatives.append(chunk)
                selectors = []
                for alternative in alternatives:
                    match = re.match(r'\s*([-+\d.eE∞]+)\s*([#<≤])(.*)', alternative, re.S)
                    if not match: raise ValueError('Invalid choice selector')
                    selectors.append(match[1] + match[2])
                    scan(match[3])
                signatures.append((index, kind, tuple(selectors)))
            else: signatures.append((index, kind, style))
    scan(value)
    return Counter(signatures)


def validate(source, target):
    issues = []
    if not target.strip(): issues.append('empty')
    if source == target: issues.append('unchanged')
    if format_tokens(source) != format_tokens(target): issues.append('tokens')
    if Counter(re.findall(r'<code>(.*?)</code>', source, re.S)) != Counter(re.findall(r'<code>(.*?)</code>', target, re.S)):
        issues.append('code-fragment')
    for method in set(re.findall(r'\b[A-Za-z_$][A-Za-z0-9_$]*\(\)', source)):
        if source.count(method) != target.count(method): issues.append('method-name'); break
    if re.search(r'\{\d+', source):
        try:
            if message_format(source) != message_format(target): issues.append('message-format')
        except ValueError: issues.append('unsupported-message-format')
    if '\ufffd' in target or any(s in target for s in ['Ã§', 'Ã£', 'â€']): issues.append('encoding')
    if source.count('\n') != target.count('\n'): issues.append('newlines')
    # Mnemonics, not the ampersands that belong to HTML entities.
    for marker in ('&', '_'):
        def markers(s):
            s = re.sub(r'<[^>]*>|&(?:#\d+|\w+);', '', s)
            return len(re.findall(r'(?<!' + re.escape(marker) + ')' + re.escape(marker) + r'(?!' + re.escape(marker) + r')[^\s]', s))
        if markers(source) != markers(target): issues.append('mnemonic-' + marker)
    if '{' in source and source.count("'") % 2 != target.count("'") % 2: issues.append('apostrophe')
    return issues


def resources(folder):
    result, dup = {}, []
    for path in sorted(Path(folder).rglob('*.properties')):
        values, duplicates = properties(path.read_text(encoding='utf-8'))
        result[path.relative_to(folder).as_posix()] = values
        dup.extend([[str(path), key] for key in duplicates])
    return result, dup


def report(catalog_path, folder, output):
    catalog = load(catalog_path)
    source, conflicts = originals(catalog)
    translated, duplicates = resources(folder)
    problems, modules, valid_total = [], [], 0
    for path in sorted(set(source) | set(translated)):
        values = translated.get(path, {})
        valid = 0
        for key, value in values.items():
            issues = ['unknown-key'] if key not in source.get(path, {}) else validate(source[path][key], value)
            if issues: problems.append({'path': path, 'key': key, 'issues': issues})
            else: valid += 1
        valid_total += valid
        modules.append({'path': path, 'original': len(source.get(path, {})), 'present': len(values), 'integrity_pass': valid})
    data = {'jars_examined': catalog['jars_examined'], 'original': sum(len(v) for v in source.values()),
            'present': sum(len(v) for v in translated.values()), 'integrity_pass': valid_total,
            'conflicts': conflicts, 'duplicates': duplicates, 'problems': problems, 'modules': modules}
    save(output, data)
    print(json.dumps({k: v for k,v in data.items() if k not in ('modules', 'conflicts', 'duplicates', 'problems')}))
    return data


def batches(catalog_path, folder, output, size):
    source, _ = originals(load(catalog_path))
    existing, _ = resources(folder)
    rows = [{'path': p, 'key': k, 'source': v, 'source_sha256': digest(v.encode()), 'translation': '', 'review': 'pending'}
            for p, values in sorted(source.items()) for k,v in sorted(values.items()) if k not in existing.get(p, {})]
    for i in range(0, len(rows), size): save(Path(output) / f'batch-{i // size:04}.json', rows[i:i+size])
    print(f'{len(rows)} missing entries')


def apply_batch(catalog_path, folder, batch):
    source, _ = originals(load(catalog_path))
    existing, _ = resources(folder)
    rows = load(batch)
    changes = []
    for row in rows:
        p, k, target = row['path'], row['key'], row['translation']
        # Never allow batch metadata to write outside the resources tree.
        path = (Path(folder) / p).resolve()
        if not path.is_relative_to(Path(folder).resolve()) or not p.endswith('.properties'): raise ValueError('Unsafe bundle path')
        original = source.get(p, {}).get(k)
        if original is None or digest(original.encode()) != row['source_sha256']: raise ValueError(f'Stale/unknown source: {p}:{k}')
        issues = validate(original, target)
        if issues: raise ValueError(f'{p}:{k}: {issues}')
        if row.get('review') != 'linguistic-reviewed': raise ValueError('Explicit linguistic review required')
        changes.append((p,k,target))
    for p,k,target in changes: existing.setdefault(p, {})[k] = target
    for p in {p for p,_,_ in changes}: write_properties(Path(folder) / p, existing[p])


def zip_bytes(files):
    import io
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw)
    return stream.getvalue()


def build():
    from verify_release import verify
    verify()
    resource_root = ROOT / 'src/main/resources'
    descriptor = ET.parse(resource_root / 'META-INF/plugin.xml').getroot()
    assert descriptor.findtext('version') == version()
    assert descriptor.find('idea-version').attrib == {'since-build': '263', 'until-build': '263.*'}
    values, dup = resources(resource_root)
    if dup: raise ValueError('Duplicate keys')
    ledger = load(ROOT / 'translations/ledger.json')
    for path, entries in values.items():
        for key, value in entries.items():
            row = ledger[path][key]
            if row['translation'] != value or validate(row['source'], value): raise ValueError(f'Invalid ledger: {path}:{key}')
            if row['status'] != 'ai-linguistic-reviewed': raise ValueError('Unreviewed translation')
    files = {p.relative_to(resource_root).as_posix(): p.read_bytes() for p in resource_root.rglob('*') if p.is_file()}
    for name in ('LICENSE', 'NOTICE', 'licenses/Apache-2.0.txt'):
        files['META-INF/' + name] = (ROOT / name).read_bytes()
    jar = zip_bytes(files)
    output = ROOT / f'dist/IntelliJ-PTBR-{version()}.zip'
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(zip_bytes({'intellij-ptbr/lib/intellij-ptbr.jar': jar}))
    with zipfile.ZipFile(output) as archive: assert archive.testzip() is None
    with zipfile.ZipFile(__import__('io').BytesIO(jar)) as archive: assert archive.testzip() is None
    print(f'{output.name}: {len(jar)} JAR bytes; sha256={digest(output.read_bytes())}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('extract'); p.add_argument('ide'); p.add_argument('output')
    for name in ('report', 'batches', 'apply'):
        p = commands.add_parser(name); p.add_argument('catalog'); p.add_argument('resources'); p.add_argument('output')
        if name == 'batches': p.add_argument('--size', type=int, default=100)
    commands.add_parser('build')
    args = parser.parse_args()
    if args.command == 'extract': extract(args.ide, args.output)
    elif args.command == 'report': report(args.catalog, args.resources, args.output)
    elif args.command == 'batches':
        if args.size < 1: parser.error('size must be positive')
        batches(args.catalog, args.resources, args.output, args.size)
    elif args.command == 'apply': apply_batch(args.catalog, args.resources, args.output)
    elif args.command == 'build': build()


if __name__ == '__main__': main()
