"""Fetch pinned public JetBrains resources using a local blobless Git index."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request
ROOT = Path(__file__).resolve().parents[1]
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'IntelliJ-PTBR-audit'}),timeout=45) as response: return response.read()
def main():
    checkout=ROOT/'work/upstream-git'; lock=ROOT/'upstream/lock.json'
    if lock.exists():
        manifest=json.loads(lock.read_text())
        for entry in manifest['resources']:
            dest=ROOT/'upstream'/entry['path']
            raw=dest.read_bytes() if dest.exists() else get(entry['url'])
            if hashlib.sha256(raw).hexdigest()!=entry['sha256']: raise ValueError('Pinned resource hash mismatch: '+entry['path'])
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        print('Verified pinned upstream',manifest['commit'],'files',len(manifest['resources']))
        return
    if not checkout.exists():
        subprocess.run(['git','clone','--depth','1','--filter=blob:none','--no-checkout','https://github.com/JetBrains/intellij-community.git',str(checkout)],check=True)
    commit=subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()
    tree=subprocess.check_output(['git','-C',str(checkout),'ls-tree','-r','--name-only',commit],text=True).splitlines()
    paths=[p for p in tree if '/messages/' in p and p.endswith('.properties') and '/test' not in p.lower() and p.startswith(('platform/','java/','plugins/git4idea/','plugins/gradle/','plugins/maven/','plugins/groovy/','plugins/kotlin/base/resources/'))]
    paths += [p for p in tree if p in ('LICENSE.txt','NOTICE.txt','plugins/kotlin/license/LICENSE.txt')]
    prefix=f'https://raw.githubusercontent.com/JetBrains/intellij-community/{commit}/'
    def fetch(path):
        dest=ROOT/'upstream'/path
        raw=dest.read_bytes() if dest.exists() else get(prefix+path)
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        return {'path':path,'url':prefix+path,'sha256':hashlib.sha256(raw).hexdigest()}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor: records=list(executor.map(fetch,paths))
    lock.parent.mkdir(exist_ok=True);lock.write_text(json.dumps({'commit':commit,'resources':records},indent=2)+'\n')
    print('Pinned upstream',commit,'files',len(records))
if __name__=='__main__': main()
