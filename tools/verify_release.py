"""Fail closed: verify release resources, source hashes, ledger and public provenance."""
from collections import defaultdict
from l10n import ROOT, decode, digest, load, properties, resources, validate


def verify():
    ledger = load(ROOT / 'translations/ledger.json')
    lock = load(ROOT / 'upstream/lock.json')
    public = {}
    for row in lock['resources']:
        path = ROOT / 'upstream' / row['path']
        assert digest(path.read_bytes()) == row['sha256'], f'Upstream hash mismatch: {path}'
        if path.suffix == '.properties': public[row['path']] = properties(decode(path.read_bytes()))[0]
    actual, duplicates = resources(ROOT / 'src/main/resources')
    assert not duplicates, duplicates
    assert set(actual) == set(ledger), 'Ledger/resource bundle mismatch'
    count = 0
    for path, rows in ledger.items():
        assert set(rows) == set(actual[path]), f'Key mismatch: {path}'
        for key, row in rows.items():
            assert actual[path][key] == row['translation'], f'Translation mismatch: {path}:{key}'
            assert row['status'] == 'ai-linguistic-reviewed', f'Unreviewed: {path}:{key}'
            assert digest(row['source'].encode()) == row['source_sha256'], f'Stale source hash: {path}:{key}'
            assert public[row['upstream']][key] == row['source'], f'Unknown public source: {path}:{key}'
            assert not validate(row['source'], row['translation']), f'Integrity error: {path}:{key}'
            count += 1
    print(f'PASS: {count} translated entries, {len(actual)} bundles; public hashes and integrity verified')


if __name__ == '__main__': verify()
