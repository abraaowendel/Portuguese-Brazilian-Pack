"""Advisory terminology/suspicion report; never equates a machine check with human review."""
import re
from l10n import ROOT, load, save


def main():
    glossary = load(ROOT/'translations/glossary.json')
    ledger = load(ROOT/'translations/ledger.json')
    issues = []
    for path, rows in ledger.items():
        for key,row in rows.items():
            # Ignore literal code/markup while looking for glossary terms.
            source = re.sub(r"<[^>]*>|`[^`]*`|'[^']*'", '', row['source']).casefold()
            target = row['translation'].casefold()
            for term, accepted in glossary.items():
                if re.search(r'\b'+re.escape(term)+r'\b',source) and not any(t in target for t in accepted):
                    issues.append({'path':path,'key':key,'term':term,'accepted':accepted})
    save(ROOT/'reports/terminology.json',issues)
    print(f'{len(issues)} terminology suggestions; advisory, context review required')


if __name__ == '__main__': main()
