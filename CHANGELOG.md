# Alterações

## 0.7.2 — 27/11/2026 — experimental

- Nome definido como Portuguese (Brazil) Pack, com descrição em inglês seguida de português brasileiro.
- Publicador: Abraao Wendel; contato abraaowendel@protonmail.com.
- Licença MIT do código próprio com copyright © 2026 Abraao Wendel; licenças e atribuições Apache dos recursos externos preservadas.
- Distribuição oficial gratuita; nenhuma cobrança, ativação paga ou dependência comercial acrescentada.
- Mesmas 10.311 traduções e ícones da versão anterior. ID do plugin preservado.

## 0.7.1 — 27/11/2026 — experimental

- Ícone original em SVG: balão de diálogo, cores do Brasil e letras PT construídas com caminhos.
- Variantes `pluginIcon.svg` e `pluginIcon_dark.svg` em META-INF, com dimensões de 40 × 40 e margem transparente. Sem bitmap embutido ou fontes externas.
- Prévias em 40, 80 e 512 pixels renderizadas pela biblioteca JSVG incluída na IDE.
- Ícones conferidos no JAR final; build e validação de estrutura aprovados.
- Mesmas 10.311 traduções em 153 bundles da 0.7.0; ZIPs anteriores preservados.

## 0.7.0 — 27/11/2026 — experimental

- 10.311 traduções em 153 bundles: 306 novas entradas, sem remover ou alterar as 10.005 anteriores. Das novas mensagens, 244 têm pelo menos oito palavras no original; essa contagem descreve o escopo, sem servir como garantia de qualidade.
- Inspeção visual da instalação existente: Configurações e Plugins em interface mista. JAR instalado 0.6.0 conferido com o artefato distribuído. Janela fechada com Cancelar, sem salvar configurações.
- Traduções de grupos e descrições de Configurações, abertura/anexação de projetos, avisos de plugins e atualizações, aparência, edição, arquivos grandes, testes e configurações de execução.
- Correção de falsos alertas que confundiam variáveis Windows como `%Path%` e porcentagens como `{0}%` com printf; testes de regressão incluídos.
- Suporte a arquivos de mensagens por versão, 23 testes aprovados, build/estrutura aprovados e Plugin Verifier com resultado Compatible contra IU-263.7307.353.
- Leitura Java conferiu 10.311 valores e 1.216 padrões MessageFormat. A renderização interativa da nova versão e a revisão humana continuam pendentes.

## 0.6.0 — 27/11/2026 — experimental

- 10.005 traduções em 153 bundles: 4.777 novas entradas, sem remover ou alterar as 5.228 da versão anterior.
- Expansão de menus, configurações, buscas, editor, geração de código, projetos, SDKs, Java, Kotlin, inspeções, refatoração, Git, Maven, Gradle, Groovy e debugger.
- Preservação explícita de trechos `<code>` e nomes de métodos sensíveis a maiúsculas/minúsculas; 21 testes automatizados.
- Versão centralizada em `gradle.properties`, ferramentas de empacotamento adaptadas a novas versões, relatório de diferenças e histórico da 0.5.0 preservado.
- Relato do usuário de que a 0.5.0 é funcional, sem atribuição de revisão humana do corpus ou validação da 0.6.0.
- Build/estrutura aprovados, Plugin Verifier offline com resultado Compatible para IU-263.7307.353, 10.005 valores e 1.105 padrões MessageFormat conferidos em Java; rebuild idêntico e fontes extraídos testados.
- Meta numérica de 10.000 ultrapassada; a revisão humana completa continua pendente. A extensão interna e os limites de licenciamento permanecem documentados.

## 0.5.0 — 27/11/2026 — experimental

- Reconstrução dos fontes a partir de um artefato de recursos; Gradle Wrapper 9.2.1 e IntelliJ Platform Gradle Plugin 2.20.1 configurados para build 263.
- 5.228 traduções em 134 bundles, comparadas com 3.182 em 161 bundles no JAR 0.4.0. O conjunto novo exige correspondência de fonte pública e valor original da build 263.7307.353; recursos sem comprovação não são herdados automaticamente.
- Mensagens completas de Java, Kotlin, Git, Maven, Gradle, Groovy, configurações, editor, inspeções e depuração. Correção de frases como “Nome de ordenar por” e “Diretórios de comparar”.
- Catálogo offline de JARs, lotes incrementais, glossário central, ledger com procedência e SHA-256, validação de propriedades/MessageFormat/HTML/atalhos, detecção de colisões e relatórios de cobertura.
- Testes automatizados Python e verificação independente de leitura Java; metadados ajustados às regras do validador de estrutura.
- 19 testes aprovados; build e estrutura aprovados; verificador binário offline retornou Compatible em IU-263.7307.353. Rebuild com ZIP idêntico e teste dos fontes extraídos.
- Documentação de instalação/reversão, contribuição, licenças e limites da API interna. Nenhuma alteração em arquivos da instalação da IDE.
- Meta de 10.000 traduções ainda pendente; sem alegação de revisão humana, teste interativo ou aprovação do Marketplace.

## 0.4.0 — artefato recebido

3.182 entradas e 161 bundles confirmados. Artefato sem fontes, scripts, testes, catálogo e licença. A cobertura informada de 8,81% usava um universo anterior que não foi fornecido; não deve ser comparada diretamente com a cobertura atual.
