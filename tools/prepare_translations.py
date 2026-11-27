"""Reconstruct resources from explicitly reviewed whole-message translations.

No word-by-word translation. Public-source and installed-source equality are mandatory.
"""
from collections import defaultdict
import re
from l10n import ROOT, decode, digest, load, originals, properties, save, validate, write_properties


def normalize(value):
    return value.replace('&', '').replace('_', '').strip().rstrip(':').rstrip('.').rstrip('…').strip().casefold()


def decorate(source, translation):
    target = translation
    if source and source[0].islower() and target and target[0].isupper():
        target = target[0].lower() + target[1:]
    if source.endswith('…'): target += '…'
    elif source.endswith('...'): target += '...'
    elif source.endswith(':'): target += ':'
    elif source.endswith('.'): target += '.'
    if source.startswith(' '): target = ' ' + target
    if source.endswith(' '): target += ' '
    for marker in ('_', '&'):
        if marker in source:
            if source.count(marker) != 1: return None
            target = marker + target
    return target


def main():
    catalog = load(ROOT / 'work/catalog.json')
    original, _ = originals(catalog)
    lock = load(ROOT / 'upstream/lock.json')
    public = defaultdict(dict)
    provenance = {}
    for row in lock['resources']:
        if not row['path'].endswith('.properties'): continue
        path = ROOT / 'upstream' / row['path']
        if digest(path.read_bytes()) != row['sha256']: raise ValueError('Upstream hash mismatch')
        values, duplicates = properties(decode(path.read_bytes()))
        if duplicates: continue
        bundle = 'messages/' + row['path'].split('/messages/', 1)[1]
        for key, value in values.items():
            public[bundle].setdefault(key, set()).add(value)
            provenance[bundle, key, value] = row['path']
    phrases = load(ROOT / 'translations/phrases.json')
    for phrase_file in sorted((ROOT / 'translations').glob('additional-phrases*.txt')):
        for line in phrase_file.read_text(encoding='utf-8').splitlines():
            if not line or line.startswith('#'): continue
            source, target = line.split(' => ', 1)
            phrases[normalize(source)] = target.rstrip('.') if source.endswith('.') else target
    # Manual authoring input, whole messages with exact keys, grouped by bundle path.
    specific = {}
    path = ''
    for message_file in sorted((ROOT / 'translations').glob('messages*.txt')):
        path = ''
        for line in message_file.read_text(encoding='utf-8').splitlines():
            if not line or line.startswith('#'): continue
            if line.startswith('['): path = line[1:-1]; continue
            key, value = line.split('=', 1)
            if not path: raise ValueError(f'Missing bundle header: {message_file}')
            if (path, key) in specific: raise ValueError(f'Duplicate authored entry: {path}:{key}')
            specific[path, key] = value.replace('\\n', '\n')
    incremental = ROOT / 'translations/incremental.json'
    if incremental.exists():
        for row in load(incremental):
            current = original.get(row['path'], {}).get(row['key'])
            if current != row['source'] or digest(current.encode()) != row['source_sha256']:
                raise ValueError('Incremental translation has stale source')
            specific[row['path'], row['key']] = row['translation']
    ledger, rejected = defaultdict(dict), []
    for bundle, values in sorted(original.items()):
        for key, source in values.items():
            if public.get(bundle, {}).get(key) != {source}: continue
            target = specific.get((bundle, key))
            method = 'whole-message-authored'
            if target is None:
                phrase = phrases.get(normalize(source))
                if phrase is None: continue
                target = decorate(source, phrase)
                method = 'reviewed-whole-phrase'
            if target is None: continue
            issues = validate(source, target)
            if issues:
                rejected.append({'path': bundle, 'key': key, 'issues': issues}); continue
            ledger[bundle][key] = {'source': source, 'source_sha256': digest(source.encode()), 'translation': target,
                                 'status': 'ai-linguistic-reviewed', 'method': method,
                                 'upstream': provenance[bundle, key, source]}
    # Remove only generated resource bundles from our own tree; never touch IDE files.
    destination = ROOT / 'src/main/resources'
    for old in destination.rglob('*.properties'): old.unlink()
    for bundle, values in ledger.items(): write_properties(destination / bundle, {k:r['translation'] for k,r in values.items()})
    save(ROOT / 'translations/ledger.json', dict(ledger))
    save(ROOT / 'reports/rejected.json', rejected)
    save(ROOT / 'reports/authored-missing.json', [{'path':p,'key':k} for p,k in specific if k not in ledger.get(p,{})])
    print('Verified, AI reviewed entries:', sum(map(len, ledger.values())), 'bundles:', len(ledger), 'rejected:', len(rejected))


if __name__ == '__main__': main()
