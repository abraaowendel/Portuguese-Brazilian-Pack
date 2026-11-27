# Contribuir

Use exclusivamente chaves e valores originais da build alvo. Registre caminho do recurso, JAR, hash do texto original e fonte pública licenciada. Não copie traduções de pacotes proprietários e não distribua recursos comerciais sem autorização explícita.

Traduza a mensagem inteira. Consulte `translations/glossary.json`; mantenha nomes de APIs, comandos, atalhos, HTML, entidades, `#ref`/`#loc`, MessageFormat, printf e marcadores de mnemônicos. Use “complementação de código”, “ponto de interrupção”, “depurador”, “repositório” e “configurações” de forma consistente; mantenha branch, commit e rebase quando forem os termos mais claros. Avalie gênero, plural e contexto em mensagens concatenadas.

Os estados técnicos de revisão e as verificações automatizadas não comprovam revisão humana nem garantem adequação contextual. Para revisão humana, registre nome/identificador do revisor, data e pares caminho/chave revisados em um arquivo próprio. Nenhum revisor humano foi registrado nesta versão. O estado aceito na importação é definido em `tools/import_batch.py`.

Siga os comandos de extração, lotes, importação e build do README. Lotes ficam em `work/`, nunca no pacote final. A importação incremental só aceita origens públicas conhecidas e hashes atuais. Não edite somente os `.properties` gerados: altere `translations/messages*.txt`, o mapa de frases ou os lotes incrementais e regenere; mantenha ledger e recursos sincronizados.

Antes de enviar alterações, execute os testes Python, `verify_release.py`, a revisão de terminologia, `buildPlugin`, `verifyPluginStructure`, `verifyPlugin` e a conferência Java. Documente verificações que não puder executar. Teste instalação, seleção de idioma, reinício, inglês como fallback e reversão em uma IDE de testes. Capture mensagens problemáticas com chave, contexto e versão, sem incluir dados confidenciais.

Não modifique a instalação da IDE. Não aumente métricas com inglês inalterado, chaves falsas, arquivos duplicados ou tradução repetida sob caminhos inventados. Repetição legítima de um mesmo rótulo em chaves reais é contada por par caminho/chave, e a quantidade de textos distintos também aparece no relatório.
