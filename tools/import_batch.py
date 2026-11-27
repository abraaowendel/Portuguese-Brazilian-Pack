"""Import an incremental reviewed batch with source freshness and public-origin gates."""
import argparse
from l10n import ROOT, decode, digest, load, originals, properties, save, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog'); parser.add_argument('batch')
    args = parser.parse_args()
    source, _ = originals(load(args.catalog))
    public = {}
    for entry in load(ROOT/'upstream/lock.json')['resources']:
        if not entry['path'].endswith('.properties'): continue
        path = ROOT/'upstream'/entry['path']
        if digest(path.read_bytes()) != entry['sha256']: raise ValueError('Upstream hash mismatch')
        bundle = 'messages/'+entry['path'].split('/messages/',1)[1]
        for key,value in properties(decode(path.read_bytes()))[0].items(): public[bundle,key,value] = True
    rows = load(args.batch)
    for row in rows:
        original = source.get(row['path'],{}).get(row['key'])
        if original is None or digest(original.encode()) != row['source_sha256']: raise ValueError('Stale/unknown source')
        if not public.get((row['path'],row['key'],original)): raise ValueError('No verified public origin')
        if row.get('review') != 'ai-linguistic-reviewed': raise ValueError('Record AI linguistic review explicitly')
        if validate(original,row['translation']): raise ValueError('Integrity validation failed')
        row['source'] = original
    destination = ROOT/'translations/incremental.json'
    previous = load(destination) if destination.exists() else []
    merged = {(r['path'],r['key']):r for r in previous}
    merged.update({(r['path'],r['key']):r for r in rows})
    save(destination,[merged[k] for k in sorted(merged)])
    print(f'Imported {len(rows)} reviewed entries. Run prepare_translations.py and verify_release.py.')


if __name__ == '__main__': main()
