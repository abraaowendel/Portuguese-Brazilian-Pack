# Ícone PT-BR

Arte vetorial original: balão de diálogo, verde/amarelo/azul inspirados no Brasil e letras PT construídas com caminhos. Sem fontes, bitmap embutido, scripts ou dependências externas. Licença MIT do projeto.

Arquivos usados pela IDE:

- `src/main/resources/META-INF/pluginIcon.svg`: tema claro, 40 × 40, com margem transparente mínima de 2 pixels.
- `src/main/resources/META-INF/pluginIcon_dark.svg`: tema escuro, com verde mais luminoso.

As prévias PNG desta pasta foram renderizadas a partir dos SVGs em 40, 80 e 512 pixels. Os SVGs, e não os PNGs, são empacotados como ícones do plugin.

Renderização reproduzível com Java 25 e a biblioteca JSVG já incluída na IDE:

```powershell
& 'C:\Program Files\JetBrains\IntelliJ IDEA\jbr\bin\java.exe' '-Djava.awt.headless=true' --class-path 'C:\Program Files\JetBrains\IntelliJ IDEA\lib\intellij.libraries.jsvg.jar' tools/IconPreview.java src/main/resources/META-INF assets/branding
```

O nome, o formato e as dimensões seguem a [documentação de ícones de plugins](https://plugins.jetbrains.com/docs/intellij/plugin-icon-file.html). Não é necessário registrar esses arquivos no descritor.
