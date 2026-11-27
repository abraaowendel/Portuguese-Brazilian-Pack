"""Run the official Plugin Verifier CLI with explicit positional arguments, offline."""
import argparse
from pathlib import Path
import subprocess
from l10n import ROOT, version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--java',default='java')
    parser.add_argument('--cli',required=True)
    parser.add_argument('--ide',required=True)
    args = parser.parse_args()
    command = [args.java, '-Dplugin.verifier.home.dir='+str(ROOT/'work/verifier-offline'),
               '-jar',str(Path(args.cli).resolve()),'check-plugin',
               str(ROOT/f'build/distributions/IntelliJ-PTBR-{version()}.zip'),str(Path(args.ide).resolve()),
               '-offline','-verification-reports-dir',str(ROOT/'reports/compatibility')]
    result = subprocess.run(command)
    raise SystemExit(result.returncode)


if __name__ == '__main__': main()
