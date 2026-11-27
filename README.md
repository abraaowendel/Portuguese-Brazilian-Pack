# Portuguese Brazilian Pack — 0.7.2 (experimental)

Plugin independente, gratuito e parcial para português brasileiro, direcionado à IntelliJ IDEA **2026.3 / build 263.***. Não é afiliado à JetBrains. Funciona sem rede após a instalação; contém somente recursos de texto, sem bytecode ou dependências adicionais além da plataforma.

**Publicador:** Abraao Wendel — [abraaowendel@protonmail.com](mailto:abraaowendel@protonmail.com). Projeto gratuito e de código aberto. Código próprio, documentação e ícone sob licença MIT, copyright © 2026 Abraao Wendel. Recursos derivados da JetBrains mantêm sua licença Apache 2.0 e atribuições.

**Estado:** 10.311 traduções em 153 bundles. A 0.7.2 atualiza o nome, a descrição bilíngue, o publicador e a identificação da licença; mantém o ícone e as traduções anteriores. As versões 0.5.0 e 0.6.0 foram confirmadas como funcionais pelo usuário. Revisão humana e validação interativa completa da versão nova continuam pendentes. Veja [COVERAGE.md](COVERAGE.md).

O mecanismo `com.intellij.languageBundle` é interno e reservado à JetBrains, segundo a [documentação oficial](https://plugins.jetbrains.com/docs/intellij/providing-translations.html). Portanto este experimento não tem garantia de compatibilidade nem de aceitação no Marketplace. A verificação binária não substitui teste visual e seleção de idioma.

## Ícone

![Ícone PT-BR](assets/branding/pluginIcon-80.png)

Balão de diálogo com cores do Brasil e letras PT. Os SVGs de 40 × 40 ficam em `src/main/resources/META-INF/pluginIcon.svg` e `pluginIcon_dark.svg`. Prévias e instruções de renderização estão em `assets/branding/`.

## Instalação e reversão

1. Na IDE, abra Settings → Plugins → engrenagem → Install Plugin from Disk.
2. Selecione `dist/IntelliJ-PTBR-0.7.2.zip`, sem extrair o arquivo.
3. Reinicie a IDE. O nome exibido é **Portuguese Brazilian Pack**; o ID continua `org.ptbr.independent.languagepack`.
4. Em Appearance & Behavior → System Settings → Language and Region, procure Português (Brasil), selecione e reinicie se solicitado. O caminho e a disponibilidade do idioma precisam ser confirmados na IDE; a extensão é interna.
5. Para reverter, selecione English e reinicie. Se a IDE não oferecer o idioma ou não iniciar corretamente, desative/remova o plugin em Plugins e reinicie. Não altere arquivos originais da instalação.

Textos ausentes devem recorrer ao inglês da plataforma; esse comportamento ainda precisa de teste no mecanismo de localização da IDE. Não instale outros pacotes PT-BR ao mesmo tempo.

## Compilar

Requisitos: Python 3.11+, Gradle Wrapper incluído e Java 25 para a build 263. O Java 21 padrão deste ambiente não serve para executar a IDE alvo. A primeira execução do Gradle precisa de rede para baixar as ferramentas; isso não se aplica ao uso do plugin instalado.

```powershell
$env:JAVA_HOME = 'C:\Program Files\JetBrains\IntelliJ IDEA\jbr'
$env:GRADLE_USER_HOME = Join-Path (Get-Location) 'work\gradle-home'
python -m unittest discover -s tests -v
python tools/verify_release.py
.\gradlew.bat --no-daemon buildPlugin verifyPluginStructure verifyPlugin '-PlocalIdePath=C:\Program Files\JetBrains\IntelliJ IDEA'
python tools/check_java.py --java "$env:JAVA_HOME\bin\java.exe"
```

Sem `localIdePath`, o Gradle tenta obter IntelliJ IDEA 2026.3.0.1. O processo não compila fontes Java do plugin porque ele contém apenas recursos. A task `verifyTranslations` verifica recursos, hashes e ledger antes de `processResources`. A classe Java em `tools/` é apenas uma ferramenta de teste, não faz parte do plugin.

Para gerar um ZIP determinístico offline, sem resolver o SDK, execute `python tools/l10n.py build`. Esse empacotador valida os recursos, mas não executa o validador de estrutura da JetBrains nem o Plugin Verifier. A versão é centralizada em `gradle.properties` e compartilhada pelos scripts e pelo build. O ZIP de entrega foi produzido com Gradle; os dois empacotadores têm metadados/nomes internos diferentes e não prometem equivalência binária entre si.

## Extrair e atualizar traduções

```powershell
python tools/l10n.py extract 'C:\Program Files\JetBrains\IntelliJ IDEA' work/catalog.json
python tools/fetch_upstream.py
python tools/l10n.py report work/catalog.json src/main/resources reports/coverage.json
python tools/l10n.py batches work/catalog.json src/main/resources work/batches --size 100
```

O extrator lê JARs e preserva seus caminhos; não os modifica. `work/catalog.json` pode conter originais comerciais da instalação e **não é distribuído**. O downloader usa Git e URLs públicas fixadas em `upstream/lock.json`, não usa traduções de outros language packs. O snapshot público acompanha os fontes, permitindo conferir as traduções sem rede. Para nova revisão pública, atualize o lock de forma explícita e refaça a comparação com a build alvo; `master` sozinho não prova compatibilidade com 263.

Edite lotes completos, consulte `translations/glossary.json`, preencha `translation` e use o valor de `review` exigido pelo importador, definido em `tools/import_batch.py`, somente depois de conferir a mensagem. Esse estado técnico não comprova revisão humana. Para registrar revisão humana, mantenha um registro separado com revisor, escopo e data, sem atribuí-lo retroativamente ao corpus inteiro.

```powershell
python tools/import_batch.py work/catalog.json work/batches/batch-0000.json
python tools/prepare_translations.py
python tools/verify_release.py
python tools/review.py
```

A importação rejeita fontes alterados, mensagens inválidas e origens não verificadas. `prepare_translations.py` reconstrói os bundles a partir de mensagens inteiras, frases inteiras revisadas e lotes incrementais. Não traduz por substituição de palavras. Entradas iguais ao inglês não contam como tradução. Os alertas terminológicos são sugestões, não decisões linguísticas automáticas.

Para reproduzir apenas o empacotamento das traduções fornecidas, o catálogo local não é necessário. Para regenerar/ampliar os recursos, é necessário extrair a instalação alvo novamente. Depois do build, `python tools/release.py` atualiza relatórios e monta os dois ZIPs de entrega.

O verificador binário pode resolver dependências transitivas da instalação pela rede. Para diagnóstico offline, `tools/run_verifier.py --java <java25> --cli <verifier-cli-1.411-all.jar> --ide <instalação>` usa o parâmetro oficial `-offline` e cache isolado em `work/verifier-offline`. Forneça o CLI já resolvido pelo Gradle. Falhas de resolução da instalação devem ser registradas, sem silenciar problemas para obter uma aprovação artificial.

## Licenças

Código próprio, ferramentas, documentação e arte: MIT, copyright © 2026 Abraao Wendel. A distribuição oficial é gratuita; a licença MIT também permite uso comercial e redistribuição por terceiros, com preservação do aviso de copyright e da licença. Recursos originais públicos e traduções derivadas: Apache 2.0, com atribuições em [NOTICE](NOTICE) e texto integral em `licenses/Apache-2.0.txt`. O Gradle Wrapper também é Apache 2.0. Termos upstream de builds são preservados separadamente. O JAR antigo sem licença, originais comerciais locais, caches e a instalação da IDE não estão no ZIP de fontes.

Publicação no GitHub/Marketplace não foi realizada. A API interna, as licenças e a qualidade linguística exigem avaliação antes de uma publicação estável.
