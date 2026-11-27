"""Verify generated resources with the actual Java properties and MessageFormat readers."""
import argparse
import base64
from pathlib import Path
import subprocess
import tempfile
import zipfile
from l10n import ROOT, load, version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--java', default='java')
    parser.add_argument('--jar', default=str(ROOT/f'build/libs/IntelliJ-PTBR-{version()}.jar'))
    parser.add_argument('--plugin-zip', help='Check the exact nested JAR in a distributable plugin ZIP')
    args = parser.parse_args()
    ledger = load(ROOT/'translations/ledger.json')
    def encoded(text): return base64.b64encode(text.encode()).decode()
    with tempfile.TemporaryDirectory() as directory:
        jar = args.jar
        if args.plugin_zip:
            with zipfile.ZipFile(args.plugin_zip) as archive:
                names = [n for n in archive.namelist() if n.endswith('.jar')]
                if len(names) != 1: raise ValueError('Expected one plugin JAR')
                jar = str(Path(directory)/'plugin.jar')
                Path(jar).write_bytes(archive.read(names[0]))
        tsv = Path(directory)/'expected.tsv'
        tsv.write_text(''.join('\t'.join(map(encoded,[path,key,row['translation'],row['source']]))+'\n'
                               for path,rows in ledger.items() for key,row in rows.items()), encoding='ascii')
        subprocess.run([args.java, str(ROOT/'tools/ResourceCheck.java'), jar, str(tsv)], check=True)


if __name__ == '__main__': main()
