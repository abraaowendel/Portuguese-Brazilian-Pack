"""Generate coverage documentation and package already-built Gradle output and full sources."""
from collections import defaultdict
import io
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
from l10n import ROOT, decode, digest, load, originals, properties, report, save, version, zip_bytes
from verify_release import verify


def quantity(value):
    return f'{value:,}'.replace(',', '.')


def percent(value):
    return f'{value:.2f}'.replace('.', ',') + '%'


def main():
    verify()
    current_version = version()
    previous_version = properties((ROOT/'gradle.properties').read_text())[0]['previousVersion']
    previous_summary = load(ROOT/f'reports/history/{previous_version}-summary.json')
    previous_count = previous_summary['translated']
    catalog = load(ROOT/'work/catalog.json')
    source, conflicts = originals(catalog)
    data = report(ROOT/'work/catalog.json', ROOT/'src/main/resources', ROOT/'reports/coverage.json')
    if data['duplicates'] or data['problems']: raise ValueError('Invalid released resources')
    ledger = load(ROOT/'translations/ledger.json')
    public = defaultdict(set)
    for entry in load(ROOT/'upstream/lock.json')['resources']:
        if not entry['path'].endswith('.properties'): continue
        path = ROOT/'upstream'/entry['path']
        bundle = 'messages/'+entry['path'].split('/messages/',1)[1]
        values, _ = properties(decode(path.read_bytes()))
        for key,value in values.items(): public[bundle,key].add(value)
    eligible = sum(public.get((p,k)) == {v} for p,values in source.items() for k,v in values.items())
    total, count = data['original'], data['integrity_pass']
    original_distinct = len({r['source'] for rows in ledger.values() for r in rows.values()})
    translated_distinct = len({r['translation'] for rows in ledger.values() for r in rows.values()})
    full = sum(r['method']=='whole-message-authored' for rows in ledger.values() for r in rows.values())
    summary = {'version':current_version,'build':catalog['product']['buildNumber'],'jars_examined':catalog['jars_examined'],
               'bundles_cataloged':len(source),'original_entries':total,'ambiguous_keys_excluded':len(conflicts),
               'public_source_eligible':eligible,'translated':count,'pending':total-count,
               'coverage_percent':round(count/total*100,4),'public_coverage_percent':round(count/eligible*100,4),
               'translated_bundles':len(ledger),'distinct_source_texts_translated':original_distinct,
               'distinct_portuguese_texts':translated_distinct,'specifically_authored_entries':full,'human_reviewed':0}
    save(ROOT/'reports/summary.json',summary)
    baseline = ROOT/'work/baseline-ledger.json'
    if baseline.exists():
        before = {(p,k):r['translation'] for p,rows in load(baseline).items() for k,r in rows.items()}
        after = {(p,k):r['translation'] for p,rows in ledger.items() for k,r in rows.items()}
        save(ROOT/'reports/translation-delta.json', {
            'from_version':previous_version,'to_version':current_version,
            'added':sorted(set(after)-set(before)), 'removed':sorted(set(before)-set(after)),
            'changed':sorted(k for k in set(before)&set(after) if before[k]!=after[k])})
    save(ROOT/'reports/catalog-errors.json',catalog['errors'])
    save(ROOT/'reports/source-conflicts.json',conflicts)
    module_totals = defaultdict(lambda: {'original':0, 'translated':0})
    for path,values in source.items():
        owner = catalog['bundles'][path]['variants'][0]['jar'].split('/')
        module = owner[1] if owner[0]=='plugins' else 'Platform'
        module_totals[module]['original'] += len(values)
        module_totals[module]['translated'] += len(ledger.get(path,{}))
    save(ROOT/'reports/module-coverage.json', dict(sorted(module_totals.items())))
    text = f'''# Cobertura — {current_version} experimental

Build de referência: **{summary['build']}** (IntelliJ IDEA {catalog['product']['version']}).

- JARs enumerados: **{quantity(catalog['jars_examined'])}**; pacotes de outros idiomas excluídos.
- Caminhos de bundles catalogados: **{len(source)}**; {len(conflicts)} chaves ambíguas excluídas.
- Originais sem ambiguidade: **{quantity(total)}**.
- Traduzidos presentes e aprovados na integridade: **{quantity(count)}**, em **{len(ledger)} bundles**.
- Pendentes no universo catalogado: **{quantity(total-count)}**.
- Cobertura no universo catalogado: **{percent(count/total*100)}**.
- Origens também confirmadas no snapshot público selecionado: **{quantity(eligible)}**; cobertura nesse subconjunto: **{percent(count/eligible*100)}**.
- Textos originais distintos atendidos: **{quantity(original_distinct)}**; textos PT-BR distintos: **{quantity(translated_distinct)}**.
- Entradas especificadas individualmente por chave: **{full}**; demais entradas usam mensagens inteiras revisadas, curtas ou longas, aplicadas somente a chaves reais.
- Entradas aprovadas nas verificações de integridade: **{quantity(count)}**; revisão humana documentada: **0**.
- Chaves desconhecidas, duplicadas ou com falha de integridade no pacote: **0**.

{'A meta numérica inicial de 10.000 entradas foi ultrapassada.' if count>10000 else 'A meta inicial de 10.000 entradas ainda não foi ultrapassada.'} Aprovação de integridade não comprova adequação linguística em todos os contextos ou revisão humana. O usuário confirmou o funcionamento geral das versões 0.5.0 e 0.6.0. A instalação existente também foi inspecionada visualmente, conforme `reports/ui-observation.json`; isso não confirma todos os fluxos da interface nem a nova versão. Nomes técnicos inalterados não contam como traduções. Repetições em chaves reais contam uma vez por par caminho/chave; não foram inventadas chaves para ampliar o total.

A versão {previous_version} continha {quantity(previous_count)} entradas em {previous_summary['translated_bundles']} bundles. O novo pacote tem {quantity(count-previous_count)} entradas a mais ({percent((count/previous_count-1)*100)} de aumento). O percentual de 8,81% informado para a versão 0.4.0 usava outro denominador, indisponível para reprodução.

“Pendentes” inclui recursos comerciais, ausências no snapshot público e mensagens ainda não traduzidas; não é uma promessa de que todas as entradas podem ser legalmente distribuídas. Spring, Spring Boot, Java EE e ferramentas Web comerciais continuam sem ampliação distribuível por falta de procedência/licença comprovadas. A varredura abrange recursos de mensagens em inglês reconhecidos pelo extrator, não todas as strings da IDE.

## Por módulo da instalação

Cada par caminho/chave é atribuído ao primeiro JAR de origem na ordem estável do catálogo, evitando contagem dupla de recursos presentes em mais de um JAR. As linhas abaixo usam o diretório do plugin da instalação; recursos de `lib/` são agrupados em Platform.

| Módulo | Originais | Traduzidos | Pendentes | Cobertura |
|---|---:|---:|---:|---:|
'''
    for module,stats in sorted(module_totals.items()):
        n,translated = stats['original'],stats['translated']
        text += f'| {module} | {n} | {translated} | {n-translated} | {percent(translated/n*100 if n else 0)} |\n'
    text += '''
## Por bundle

| Caminho original / módulo | Originais | Traduzidos | Pendentes | Cobertura |
|---|---:|---:|---:|---:|
'''
    for module in data['modules']:
        n, translated = module['original'], module['integrity_pass']
        text += f"| `{module['path']}` | {n} | {translated} | {n-translated} | {percent(translated/n*100 if n else 0)} |\n"
    (ROOT/'COVERAGE.md').write_text(text,encoding='utf-8')
    # Ship exactly the ZIP that underwent Gradle structure/binary verification.
    built = ROOT/f'build/distributions/IntelliJ-PTBR-{current_version}.zip'
    raw = built.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.testzip(): raise ValueError('Broken plugin ZIP')
        jars = [n for n in archive.namelist() if n.endswith('.jar')]
        if len(jars)!=1: raise ValueError('Unexpected JAR count')
        with zipfile.ZipFile(io.BytesIO(archive.read(jars[0]))) as jar:
            if jar.testzip(): raise ValueError('Broken plugin JAR')
            descriptor = ET.fromstring(jar.read('META-INF/plugin.xml'))
            if descriptor.findtext('version')!=current_version: raise ValueError('Stale build')
            actual_bundles = {n for n in jar.namelist() if n.endswith('.properties')}
            if actual_bundles != set(ledger): raise ValueError('Unexpected resource bundle set')
            for p,rows in ledger.items():
                parsed, duplicate = properties(decode(jar.read(p)))
                if duplicate or parsed!={k:r['translation'] for k,r in rows.items()}: raise ValueError('Stale build resources')
    dest = ROOT/'dist'; dest.mkdir(exist_ok=True)
    (dest/built.name).write_bytes(raw)
    files = {}
    for directory in ['tools','tests','src','translations','reports','upstream','licenses','gradle','assets']:
        for path in (ROOT/directory).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix.lower() != '.md':
                files[f'IntelliJ-PTBR-{current_version}/'+path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for path in ROOT.iterdir():
        if path.is_file() and (path.suffix == '.kts' or path.name in ('README.md','LICENSE','NOTICE','.gitignore','gradlew','gradlew.bat','gradle.properties')):
            files[f'IntelliJ-PTBR-{current_version}/'+path.name] = path.read_bytes()
    source_zip = dest/f'IntelliJ-PTBR-{current_version}-source.zip'
    source_zip.write_bytes(zip_bytes(files))
    with zipfile.ZipFile(source_zip) as archive:
        if archive.testzip(): raise ValueError('Broken source ZIP')
        assert not any('/work/' in n or '/legacy/' in n or n.endswith('intellij-ptbr.jar') for n in archive.namelist())
    artifacts = [dest/built.name,source_zip]
    checksums = ''.join(f'{digest(p.read_bytes())}  {p.name}\n' for p in artifacts)
    (dest/f'SHA256SUMS-{current_version}.txt').write_text(checksums,encoding='ascii')
    (dest/'SHA256SUMS.txt').write_text(checksums,encoding='ascii')
    print('Release ZIPs and SHA256SUMS.txt generated')


if __name__ == '__main__': main()
