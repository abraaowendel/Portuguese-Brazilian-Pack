<div align="center">

# 🇧🇷 Portuguese Brazilian Pack

**Seu IntelliJ IDEA, mais perto do português brasileiro.**

Pacote de idioma gratuito e de código aberto, com tradução parcial da interface para PT-BR.

![Idioma](https://img.shields.io/badge/idioma-PT--BR-009739?style=flat-square)
![IDE](https://img.shields.io/badge/IntelliJ_IDEA-2026.3-087CFA?style=flat-square)
![Status](https://img.shields.io/badge/status-experimental-FFCC29?style=flat-square)
![Licença](https://img.shields.io/badge/código_próprio-MIT-009739?style=flat-square)

[**Downloads**](https://github.com/abraaowendel/Portuguese-Brazilian-Pack/releases) · [**Reportar um problema**](https://github.com/abraaowendel/Portuguese-Brazilian-Pack/issues) · [**Contato**](mailto:abraaowendel@protonmail.com)

</div>

---

## Sobre o projeto

O **Portuguese Brazilian Pack** aproxima a experiência do IntelliJ IDEA de quem prefere trabalhar em português brasileiro. A tradução abrange mensagens de menus, configurações, projetos, editor e ferramentas de desenvolvimento.

Funciona **offline após a instalação** e contém recursos de texto e ícones, sem código executável próprio do plugin.

| Na versão 0.11.0 | Detalhes |
| --- | --- |
| Traduções | **19.618 mensagens** em 160 bundles de recursos |
| Cobertura | **25,57%** do catálogo; **56,07%** das mensagens públicas elegíveis |
| Áreas contempladas | Interface, Java, Kotlin, Git, Maven, Gradle e depuração |
| Plataforma alvo | IntelliJ IDEA **2026.3**, builds **263.*** |
| Disponibilidade | Gratuito e de código aberto |

> **Em desenvolvimento:** a tradução é parcial e alguns textos permanecem em inglês. A revisão humana completa e a validação de todos os fluxos da versão atual ainda estão pendentes.

## Instalação

1. Acesse [Releases](https://github.com/abraaowendel/Portuguese-Brazilian-Pack/releases) e, quando disponível, baixe o **ZIP instalável**: `IntelliJ-PTBR-0.11.0.zip`.
2. No IntelliJ IDEA, abra **Settings → Plugins**.
3. Clique na **engrenagem → Install Plugin from Disk…**.
4. Selecione o ZIP **sem extrair** e reinicie a IDE.
5. Em **Settings → Appearance & Behavior → System Settings → Language and Region**, procure **Português (Brasil)**. Se disponível, selecione o idioma e reinicie novamente.

O caminho das configurações e a disponibilidade do idioma podem variar conforme a build. Evite instalar mais de um pacote PT-BR ao mesmo tempo.

<details>
<summary><strong>Como voltar ao inglês ou remover o pacote</strong></summary>

Selecione **English** nas configurações de idioma e reinicie. Para remover o pacote, abra **Settings → Plugins**, localize **Portuguese Brazilian Pack** e escolha desativar ou desinstalar.

Se a IDE não iniciar corretamente, remova o plugin pelo mecanismo de recuperação da IDE. Preserve os arquivos originais da instalação.

</details>

## Compatibilidade

O projeto utiliza `com.intellij.languageBundle`, uma extensão interna que a [documentação da JetBrains](https://plugins.jetbrains.com/docs/intellij/providing-translations.html) reserva à própria JetBrains. Ela pode mudar entre versões da plataforma, e seu uso exige esclarecimento antes da publicação no Marketplace.

As verificações de integridade e estrutura não substituem testes da interface. As versões 0.5.0 e 0.6.0 foram confirmadas como funcionais pelo usuário; a versão atual ainda precisa de validação interativa completa.

Este é um projeto independente, sem afiliação ou endosso da JetBrains. **Não há aprovação do Marketplace confirmada.**

## Contribua

[Abra uma issue](https://github.com/abraaowendel/Portuguese-Brazilian-Pack/issues) com a versão e build da IDE, versão do plugin, texto exibido, contexto e sugestão de tradução. Capturas de tela devem estar sem dados privados.

Consulte `translations/glossary.json` e preserve atalhos, nomes de APIs, marcações e parâmetros como `{0}` e `%s`. Atualize as fontes das traduções e regenere os recursos, mantendo o ledger sincronizado.

<details>
<summary><strong>Compilar e verificar o projeto</strong></summary>

Requisitos: **Python 3.11+**, **Java 25** e o Gradle Wrapper incluído. A primeira execução do Gradle precisa de internet para obter as dependências.

Exemplo no Windows, usando o runtime de uma instalação compatível da IDE:

```powershell
$env:JAVA_HOME = 'C:\Program Files\JetBrains\IntelliJ IDEA\jbr'
$env:GRADLE_USER_HOME = Join-Path (Get-Location) 'work\gradle-home'
python -m unittest discover -s tests -v
python tools/verify_release.py
.\gradlew.bat --no-daemon buildPlugin verifyPluginStructure '-PlocalIdePath=C:\Program Files\JetBrains\IntelliJ IDEA'
```

O ZIP compilado fica em `build/distributions/`. Ajuste os caminhos conforme sua instalação. Sem `localIdePath`, o Gradle tenta obter a versão da IDE definida pelo projeto.

Para executar o Plugin Verifier e conferir a leitura dos recursos em Java:

```powershell
.\gradlew.bat --no-daemon verifyPlugin '-PlocalIdePath=C:\Program Files\JetBrains\IntelliJ IDEA'
python tools/check_java.py --java "$env:JAVA_HOME\bin\java.exe"
```

A versão é centralizada em `gradle.properties`. O empacotamento alternativo `python tools/l10n.py build` funciona offline, mas não executa os validadores da JetBrains.

</details>

<details>
<summary><strong>Atualizar os recursos de tradução</strong></summary>

```powershell
python tools/l10n.py extract 'C:\Program Files\JetBrains\IntelliJ IDEA' work/catalog.json
python tools/fetch_upstream.py
python tools/l10n.py batches work/catalog.json src/main/resources work/batches --size 100
```

Edite mensagens inteiras nos lotes e confira o estado de revisão exigido por `tools/import_batch.py`. Depois, importe e valide:

```powershell
python tools/import_batch.py work/catalog.json work/batches/batch-0000.json
python tools/prepare_translations.py
python tools/verify_release.py
python tools/review.py
```

Use somente fontes públicas licenciadas e compatíveis com a build alvo. O catálogo extraído da instalação pode conter recursos comerciais e deve permanecer local, em `work/`. Não publique a instalação da IDE nem copie traduções de pacotes proprietários.

</details>

## Licença e autoria

Mantido por **Abraao Wendel** · [abraaowendel@protonmail.com](mailto:abraaowendel@protonmail.com)

Código próprio, ferramentas, documentação e arte: **MIT**, copyright © 2026 Abraao Wendel. A distribuição oficial é gratuita; a licença também permite uso comercial e redistribuição, respeitados seus termos.

Os recursos derivados da JetBrains mantêm a **licença Apache 2.0** e suas atribuições. Consulte `LICENSE`, `NOTICE` e `licenses/Apache-2.0.txt` nos fontes.

---

<div align="center">
<sub>Free, open-source Brazilian Portuguese language pack for IntelliJ IDEA, providing partial UI translation.</sub>
</div>
