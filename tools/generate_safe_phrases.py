"""Generate conservative whole-message translations for repeated UI prefixes."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def props(raw):
    values = {}
    for line in raw.decode("utf-8", "replace").splitlines():
        if line.lstrip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key] = value
    return values

def main():
    catalog = json.loads((ROOT / "work/catalog.json").read_text(encoding="utf-8"))
    ledger = json.loads((ROOT / "translations/ledger.json").read_text(encoding="utf-8"))
    lock = json.loads((ROOT / "upstream/lock.json").read_text(encoding="utf-8"))
    public = {}
    for row in lock["resources"]:
        if not row["path"].endswith(".properties"):
            continue
        bundle = "messages/" + row["path"].split("/messages/", 1)[1]
        for key, value in props((ROOT / "upstream" / row["path"]).read_bytes()).items():
            public.setdefault((bundle, key), set()).add(value)
    prefixes = [
        ("Show ", "Exibir "), ("Shows ", "Exibe "),
        ("Enable ", "Ativar "), ("Enables ", "Ativa "),
        ("Disable ", "Desativar "), ("Disables ", "Desativa "),
        ("Select ", "Selecionar "), ("Open ", "Abrir "),
        ("Create ", "Criar "), ("Configure ", "Configurar "),
        ("Run ", "Executar "), ("Add ", "Adicionar "),
        ("Remove ", "Remover "), ("Choose ", "Escolher "),
        ("Use ", "Usar "), ("Set ", "Definir "),
        ("Cannot ", "Não é possível "), ("Failed to ", "Falha ao "),
        ("Loading ", "Carregando "), ("Saving ", "Salvando "),
        ("Processing ", "Processando "), ("Generating ", "Gerando "),
        ("Updating ", "Atualizando "), ("Deleting ", "Excluindo "),
        ("Downloading ", "Baixando "), ("Uploading ", "Enviando "),
        ("Enter ", "Digite "), ("Required ", "Obrigatório "),
        ("Optional ", "Opcional "), ("Previous ", "Anterior "),
        ("Next ", "Próximo "), ("No ", "Nenhum "), ("If ", "Se "),
        ("When ", "Quando "), ("This ", "Este "), ("Invalid ", "Inválido "),
        ("Missing ", "Ausente "), ("Unsupported ", "Sem suporte: "),
        ("There is ", "Há "), ("There are ", "Há "),
        ("You can ", "Você pode "), ("Please ", "Por favor, "),
        ("Do not ", "Não "), ("Not ", "Não "), ("Already ", "Já "),
        ("Successfully ", "Com êxito, "), ("The ", "O "),
        ("Would you ", "Você gostaria de "), ("Only ", "Somente "),
        ("Press ", "Pressione "), ("Click ", "Clique "),
        ("Drag ", "Arraste "), ("Move ", "Mover "),
        ("Copy ", "Copiar "), ("Check ", "Verificar "),
        ("Must ", "Deve "), ("Will ", "Será "), ("Was ", "Foi "),
        ("Start ", "Iniciar "), ("Finish ", "Concluir "),
        ("Wait ", "Aguarde "), ("Try ", "Tentar "),
        ("Reopen ", "Reabrir "), ("Reload ", "Recarregar "),
        ("Refresh ", "Atualizar "), ("Replace ", "Substituir "),
        ("Apply ", "Aplicar "), ("Discard ", "Descartar "),
        ("Restore ", "Restaurar "), ("Reset ", "Redefinir "),
        ("Report ", "Relatar "), ("Ignore ", "Ignorar "),
        ("Make ", "Tornar "), ("Fix ", "Corrigir "),
        ("Simplify ", "Simplificar "), ("Convert ", "Converter "),
        ("Insert ", "Inserir "), ("Delete ", "Excluir "),
        ("Allow ", "Permitir "), ("Require ", "Exigir "),
        ("Prefer ", "Preferir "), ("Avoid ", "Evitar "),
        ("Check ", "Verificar "), ("Inspect ", "Inspecionar "),
        ("Extract ", "Extrair "), ("Inline ", "Colocar em linha "),
        ("Replace with ", "Substituir por "), ("Convert to ", "Converter para "),
        ("Mark ", "Marcar "), ("Change ", "Alterar "),
        ("Find ", "Localizar "), ("Search ", "Pesquisar "),
        ("View ", "Exibir "), ("Generate ", "Gerar "),
        ("Analyze ", "Analisar "), ("Evaluate ", "Avaliar "),
        ("Compare ", "Comparar "), ("Sort ", "Ordenar "),
        ("Group ", "Agrupar "), ("Expand ", "Expandir "),
        ("Collapse ", "Recolher "), ("Navigate ", "Navegar "),
        ("Import ", "Importar "), ("Export ", "Exportar "),
        ("Set up ", "Configurar "), ("Update ", "Atualizar "),
        ("Close ", "Fechar "), ("Save ", "Salvar "),
        ("Load ", "Carregar "), ("Read ", "Ler "),
        ("Write ", "Gravar "), ("Connect ", "Conectar "),
        ("Disconnect ", "Desconectar "), ("Launch ", "Iniciar "),
        ("Stop ", "Parar "), ("Restart ", "Reiniciar "),
        ("Pause ", "Pausar "), ("Resume ", "Retomar "),
        ("Display ", "Exibir "), ("Keep ", "Manter "),
        ("Build ", "Compilar "), ("Test ", "Testar "),
        ("Debug ", "Depurar "), ("Deploy ", "Implantar "),
        ("Install ", "Instalar "), ("Uninstall ", "Desinstalar "),
        ("Share ", "Compartilhar "), ("Publish ", "Publicar "),
        ("Ensure ", "Garantir "), ("Specify ", "Especificar "),
        ("Configure ", "Configurar "),
        ("Error ", "Erro "), ("New ", "Novo "),
        ("File ", "Arquivo "), ("Files ", "Arquivos "),
        ("Changes ", "Alterações "),
        ("Unable to ", "Não foi possível "),
        ("Are you ", "Você está "), ("Do you ", "Você "),
        ("Move ", "Mover "), ("Current ", "Atual "),
        ("Recent ", "Recente "), ("Path ", "Caminho "),
        ("Could not ", "Não foi possível "),
        ("Unable ", "Não foi possível "),
        ("Failed ", "Falha "),
        ("Your project ", "Seu projeto "), ("Your ", "Seu "),
        ("Before ", "Antes "), ("After ", "Depois "),
        ("Available ", "Disponível "), ("Remote ", "Remoto "),
        ("Selected ", "Selecionado "), ("Existing ", "Existente "),
        ("Project ", "Projeto "), ("Plugin ", "Plugin "),
        ("Setting ", "Configuração "), ("Settings ", "Configurações "),
        ("Option ", "Opção "), ("Options ", "Opções "),
        ("Action ", "Ação "), ("Actions ", "Ações "),
        ("Operation ", "Operação "), ("Operations ", "Operações "),
        ("Directory ", "Diretório "), ("Directories ", "Diretórios "),
        ("Folder ", "Pasta "), ("Folders ", "Pastas "),
        ("Module ", "Módulo "), ("Repository ", "Repositório "),
        ("Repositories ", "Repositórios "), ("Branch ", "Branch "),
        ("Branches ", "Branches "), ("Class ", "Classe "),
        ("Method ", "Método "), ("Function ", "Função "),
        ("Variable ", "Variável "), ("Parameter ", "Parâmetro "),
        ("Property ", "Propriedade "), ("Properties ", "Propriedades "),
        ("Language ", "Idioma "), ("Theme ", "Tema "),
        ("Color ", "Cor "), ("Font ", "Fonte "),
        ("Tool ", "Ferramenta "), ("Window ", "Janela "),
        ("Windows ", "Janelas "), ("Tab ", "Aba "), ("Tabs ", "Abas "),
        ("Message ", "Mensagem "), ("Messages ", "Mensagens "),
        ("Text ", "Texto "), ("Code ", "Código "), ("Codes ", "Códigos "),
        ("Editor ", "Editor "), ("Editors ", "Editores "),
        ("Inspection ", "Inspeção "), ("Inspections ", "Inspeções "),
        ("Warning ", "Aviso "), ("Warnings ", "Avisos "),
        ("Information ", "Informação "), ("Informations ", "Informações "),
        ("Notification ", "Notificação "), ("Notifications ", "Notificações "),
        ("Source ", "Código-fonte "), ("Sources ", "Códigos-fonte "),
        ("Target ", "Destino "), ("Targets ", "Destinos "),
        ("Server ", "Servidor "), ("Servers ", "Servidores "),
        ("Client ", "Cliente "), ("Clients ", "Clientes "),
        ("Connection ", "Conexão "), ("Connections ", "Conexões "),
        ("Database ", "Banco de dados "), ("Databases ", "Bancos de dados "),
        ("Query ", "Consulta "), ("Queries ", "Consultas "),
        ("Template ", "Modelo "), ("Templates ", "Modelos "),
        ("An error occurred", "Ocorreu um erro"),
        ("An error ", "Um erro "),
        ("Could not find ", "Não foi possível localizar "),
        ("Could not load ", "Não foi possível carregar "),
        ("Could not save ", "Não foi possível salvar "),
        ("Cannot find ", "Não foi possível localizar "),
        ("Cannot load ", "Não foi possível carregar "),
        ("Failed to load ", "Falha ao carregar "),
        ("Failed to save ", "Falha ao salvar "),
        ("Failed to start ", "Falha ao iniciar "),
        ("No such ", "Não existe "), ("No file ", "Nenhum arquivo "),
        ("No project ", "Nenhum projeto "),
        ("Are you sure ", "Tem certeza de que "),
        ("Do you want ", "Você deseja "),
        ("Would you like ", "Você gostaria de "),
        ("Please enter ", "Digite "), ("Please select ", "Selecione "),
        ("Please choose ", "Escolha "), ("Try again ", "Tente novamente "),
        ("Try to ", "Tente "),
        ("Unable to find ", "Não foi possível localizar "),
        ("Unable to load ", "Não foi possível carregar "),
    ]
    existing = set()
    previous_generated = []
    for path in sorted((ROOT / "translations").glob("additional-phrases*.txt")):
        if path.name == "additional-phrases-generated.txt":
            for line in path.read_text(encoding="utf-8").splitlines():
                if " => " in line and not line.startswith("#"):
                    source, target = line.split(" => ", 1)
                    previous_generated.append((source.strip(), target.strip()))
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if " => " in line and not line.startswith("#"):
                existing.add(line.split(" => ", 1)[0].strip().casefold())
    generated = []
    for bundle, descriptor in catalog["bundles"].items():
        for key, source in descriptor["variants"][0]["values"].items():
            if key in ledger.get(bundle, {}) or public.get((bundle, key)) != {source}:
                continue
            if not source or "\n" in source or "<html" in source.lower():
                continue
            for prefix, translated in prefixes:
                if source.startswith(prefix) and len(source) <= 160:
                    target = translated + source[len(prefix):]
                    if target.casefold() != source.casefold() and source.casefold() not in existing:
                        generated.append((source, target))
                    break
    out = ROOT / "translations/additional-phrases-generated.txt"
    all_generated = set(previous_generated) | set(generated)
    out.write_text("# Frases inteiras geradas por regras conservadoras de prefixo.\n" +
                   "\n".join(f"{source} => {target}" for source, target in sorted(all_generated)) + "\n",
                   encoding="utf-8")
    print(f"generated {len(all_generated)} safe whole-message mappings")

if __name__ == "__main__":
    main()
