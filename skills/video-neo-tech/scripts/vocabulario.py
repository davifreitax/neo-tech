"""O que mostrar quando Davi fala cada coisa. A regra da edição é literal: falou, apareceu."""
import re
import unicodedata

# (palavras, o que entra na cena). tela = conteúdo do aparelho; quem = pessoa ou objeto; fundo = lugar
MOSTRA = [
    (r"planilhas?|excel|tabela", {"tela": "planilha"}), (r"estoque|inventario", {"tela": "estoque", "fundo": "almoxarifado"}),
    (r"graficos?|vendas|faturamento|resultados?|lucro", {"tela": "grafico"}), (r"paine(l|is)|indicador(es)?|dashboard", {"tela": "painel"}),
    (r"relatorios?|resumos?", {"tela": "relatorio"}), (r"whatsapp|mensage(m|ns)|zap", {"tela": "whatsapp", "aparelho": "celular"}),
    (r"e-?mails?", {"tela": "email"}), (r"notas? fisca(l|is)|boletos?", {"tela": "nota"}), (r"contratos?", {"tela": "documento"}),
    (r"documentos?|arquivos?|pastas?", {"tela": "arquivos"}), (r"codigos?|programa(r|cao|dor)|software|desenvolv\w+", {"tela": "codigo", "aparelho": "monitor", "fundo": "desenvolvimento"}),
    (r"sites?|pagina", {"tela": "site"}), (r"loja (online|virtual)|e-?commerce", {"tela": "loja"}), (r"agendas?|agendamentos?|calendario|reunioes marcadas", {"tela": "agenda"}),
    (r"videochamadas?|reuniao online", {"tela": "reuniao"}), (r"cameras?|monitoramento", {"tela": "cameras", "fundo": "monitoramento"}),
    (r"erros?|trav(a|ou|ando|ado)|caiu|caindo|parou|fora do ar", {"tela": "erro"}), (r"virus|golpes?|hackers?|invasao|seguranca|protegid[oa]s?|protecao", {"tela": "seguranca"}),
    (r"backups?|copia de seguranca", {"tela": "backup"}), (r"pix|pagamentos?|pagar", {"tela": "pagamento", "aparelho": "celular"}),
    (r"mapas?|rotas?|entregas|entregador(es)?|delivery|localizacao", {"tela": "mapa", "aparelho": "celular"}), (r"senhas?|login|acesso", {"tela": "login"}),
    (r"google|buscas?|pesquisa(r|s)?", {"tela": "busca"}), (r"projetos? 3d|planta (baixa|3d)|neo planner", {"tela": "projeto3d", "aparelho": "monitor"}),
    (r"inteligencia artificial|ia|robos?|assistente (virtual|de ia)?|automacao", {"quem": "robo"}), (r"armadura|super-?heroi", {"quem": "armadura"}),
    (r"notebooks?", {"quem": "notebook"}), (r"computador(es)?|pcs?", {"quem": "pc"}), (r"impressoras?", {"quem": "impressora"}), (r"roteador(es)?|wi-?fi", {"quem": "roteador"}),
    (r"servidor(es)?|data ?center|racks?", {"fundo": "datacentergrande"}), (r"cabos?", {"quem": "bobinacabo", "fundo": "passagemdecabos"}), (r"rede", {"tela": "rede"}), (r"carros?|veiculos?|frota", {"quem": "carro", "fundo": "estacionamento"}),
    (r"atend(e|er|imento|ente|entes)|telefones?|ligac(ao|oes)", {"quem": "mulher:atendendo", "fundo": "atendimento"}), (r"clientes?", {"quem": "mulher:celular", "fundo": "loja"}),
    (r"equipes?|funcionarios?|time|colaborador(es)?", {"fundo": "equipe"}), (r"empresas?|escritorios?|negocios?", {"fundo": "escritorio"}), (r"reuniao|reunioes", {"fundo": "reuniao"}),
    (r"chefes?|diretor(ia|es)?|donos?", {"quem": "homem:confiante", "fundo": "diretoria"}), (r"supermercados?|mercadinho", {"fundo": "supermercado"}), (r"lojas?|comercio", {"fundo": "loja"}),
    (r"farmacias?", {"fundo": "farmacia"}), (r"padarias?", {"fundo": "padaria"}), (r"restaurantes?", {"fundo": "restaurante"}), (r"lanchonetes?", {"fundo": "lanchonete"}), (r"cafeterias?", {"fundo": "cafe"}),
    (r"clinicas?|consultorios?|medic[oa]s?", {"fundo": "consultorio"}), (r"hospita(l|is)", {"fundo": "hospital"}), (r"dentistas?", {"fundo": "odontologia"}), (r"escolas?|professor(a|es)?|alunos?", {"fundo": "saladeaula"}),
    (r"cursos?|treinamentos?|ensinar|aprender", {"quem": "mulher:apresentando", "fundo": "treinamento"}), (r"fabricas?|industrias?", {"fundo": "fabrica"}), (r"oficinas?|mecanic[oa]s?", {"fundo": "oficinamecanica"}),
    (r"armaze(m|ns)|galp(ao|oes)|deposito", {"fundo": "armazem"}), (r"obras?|construcao", {"fundo": "obra"}), (r"fazendas?|agro\w*|campo", {"fundo": "fazenda"}), (r"academias?", {"fundo": "academia"}), (r"hote(l|is)", {"fundo": "recepcaodehotel"}),
    (r"bancos?", {"fundo": "banco"}), (r"sal(ao|oes) de beleza", {"fundo": "salaobeleza"}), (r"barbearias?", {"fundo": "barbearia"}), (r"advogad[oa]s?|juridico", {"fundo": "juridico"}), (r"contador(es)?|contabilidade", {"fundo": "contabilidade"}),
    (r"casas?", {"fundo": "salaestar"}), (r"cidades?", {"fundo": "centrodacidade"}), (r"ruas?", {"fundo": "rua"}), (r"cinema|filmes?", {"fundo": "cinema"}), (r"energia solar|placas solares", {"fundo": "usinasolar"}),
    (r"problemas?|dificuldades?|preocupa\w+", {"quem": "homem:preocupado"}), (r"estress\w+|correria|sobrecarga", {"quem": "mulher:estressado"}), (r"raiva|irrita\w+", {"quem": "homem:raiva"}), (r"cansa\w+|exaust\w+", {"quem": "homem:cansado"}),
    (r"duvidas?|nao sabe|como faz", {"quem": "mulher:duvida"}), (r"ideias?|soluc(ao|oes)|descobri\w*", {"quem": "mulher:ideia"}), (r"pens(a|ar|e|ando)", {"quem": "homem:pensando"}), (r"demora|esperando|atras\w+|tempo", {"quem": "homem:atrasado"}),
    (r"cresc\w+|sucesso|ganh(a|ar|ou)|venc(e|er|eu)|frente", {"quem": "mulher:comemorando"}), (r"feliz(es)?|satisfeit[oa]s?|content\w+", {"quem": "mulher:feliz"}), (r"parceria|acordo|fechar negocio", {"quem": "dupla:acordo", "fundo": "reuniao"}),
    (r"perd(e|er|eu|a)|prejuizos?|frustra\w+", {"quem": "homem:decepcionado"}), (r"surpres\w+|susto", {"quem": "homem:surpreso"}), (r"milagre|sozinha", {"quem": "mulher:duvida"}),
    # segunda leva: componentes e informática
    (r"placas?[- ]mae", {"quem": "placamae", "fundo": "bancadadehardware"}), (r"processador(es)?|cpu", {"quem": "processador", "fundo": "bancadadehardware"}), (r"placas? de video|gpu", {"quem": "placavideo", "fundo": "montagemdepc"}),
    (r"memorias?( ram)?", {"quem": "memoria", "fundo": "bancadadehardware"}), (r"ssd|armazenamento", {"quem": "ssd", "fundo": "bancadadehardware"}), (r"hd|disco rigido", {"quem": "hd", "fundo": "bancadadehardware"}), (r"fonte de alimentacao", {"quem": "fontepc", "fundo": "bancadadehardware"}),
    (r"coolers?|superaquec\w+|esquent\w+|temperatura", {"quem": "cooler", "fundo": "montagemdepc"}), (r"gabinetes?", {"quem": "gabinete", "fundo": "montagemdepc"}), (r"teclados?", {"quem": "teclado"}), (r"mouse", {"quem": "mouse"}), (r"fones?( de ouvido)?|headset", {"quem": "headset"}), (r"webcam", {"quem": "webcam"}),
    (r"pen ?drives?", {"quem": "pendrive"}), (r"chips?|semicondutor(es)?", {"quem": "chip", "fundo": "fabricadechips"}), (r"baterias?", {"quem": "bateria"}), (r"hardware|componentes|pecas do computador", {"fundo": "mundoplacamae"}), (r"mont(ar|agem|o|amos) (de |o |um |seu )?(pc|computador)", {"quem": "homem:consertando", "fundo": "montagemdepc"}),
    (r"consert\w+|manutencao|assistencia tecnica|repar\w+", {"quem": "homem:consertando", "fundo": "assistencia"}), (r"formatar|formatacao|atualiz\w+|instal(ar|acao|ando)", {"tela": "instalando"}), (r"lent[oa]s?|lentidao|desempenho", {"tela": "hardware"}), (r"loja de informatica", {"fundo": "lojadeinformatica"}), (r"gamers?|jogos?|jogar", {"quem": "homem:jogando", "fundo": "quartogamer"}),
    # redes e nuvem
    (r"nuvem|cloud", {"fundo": "mundonuvem"}), (r"fibra( optica)?", {"quem": "fibra", "fundo": "fusaodefibra"}), (r"internet|conexao|velocidade", {"tela": "velocidade"}), (r"antenas?|sinal", {"fundo": "antenas"}), (r"satelites?", {"quem": "satelite", "fundo": "mundointernet"}), (r"provedor(es)?", {"fundo": "provedorbackbone"}),
    (r"infraestrutura( de rede)?|cabeamento", {"fundo": "racknarede"}), (r"pontos? de rede|conector(es)?|rj ?45", {"quem": "conector", "fundo": "bancadaderede"}), (r"mundo|global(izado)?", {"fundo": "mundointernet"}), (r"ataques?|ciberseguranca|firewall", {"fundo": "soc"}), (r"cadeado|criptografi\w+|privacidade", {"quem": "cadeado", "fundo": "mundoseguranca"}),
    # casa inteligente
    (r"automacao residencial|casas? (inteligente|automatizada)s?|smart home", {"fundo": "salainteligente"}), (r"lampadas?|luz(es)?|iluminacao", {"quem": "lampada", "fundo": "centraldecasa"}), (r"fechaduras?( digita(l|is))?", {"quem": "portainteligente", "fundo": "portadacasa"}), (r"portao|portoes", {"fundo": "portaodegaragem"}), (r"garagem", {"fundo": "garagem"}),
    (r"alexa|assistente de voz|comando de voz", {"quem": "assistentevoz", "fundo": "salainteligente"}), (r"cortinas?", {"quem": "cortina", "fundo": "quartointeligente"}), (r"robo aspirador|aspirador", {"quem": "aspirador", "fundo": "salainteligente"}), (r"controla(r|ndo)? a casa|pelo celular", {"tela": "casa", "aparelho": "celular"}), (r"cozinha", {"fundo": "cozinhainteligente"}), (r"quarto", {"fundo": "quartointeligente"}),
    (r"banheiro", {"fundo": "banheiro"}), (r"piscina", {"fundo": "areadelazer"}), (r"churrasco", {"fundo": "churrasco"}), (r"jardim", {"fundo": "jardiminteligente"}), (r"apartamento", {"fundo": "apartamento"}), (r"carros? eletricos?", {"fundo": "carroeletrico"}), (r"conta de luz|economi[az]\w* energia|energia", {"fundo": "energiadacasa"}),
    # cidade e transporte
    (r"noite|madrugada", {"fundo": "centroanoite"}), (r"onibus", {"fundo": "pontodeonibus"}), (r"trem|metro", {"fundo": "estacaodetrem"}), (r"aviao|avioes", {"fundo": "aeroporto"}), (r"aeroporto|viag(em|ens)|viajar", {"quem": "homem:viajando", "fundo": "saguaodeaeroporto"}), (r"caminh(ao|oes)|estradas?|rodovias?", {"fundo": "rodovia"}), (r"motoboys?|motos?", {"fundo": "motoboy"}), (r"cidades? inteligentes?|futuro", {"fundo": "cidadeinteligente"}),
    (r"parque|parquinho", {"fundo": "parquinho"}), (r"futebol|gol", {"fundo": "campodefutebol"}), (r"bairro|vizinh\w+", {"fundo": "bairroresidencial"}), (r"propaganda|outdoor", {"fundo": "outdoordecidade"}), (r"feira", {"fundo": "feiralivre"}), (r"dirig(ir|indo)|motoristas?", {"quem": "homem:dirigindo", "fundo": "estacionamento"}),
    # comércio e serviços
    (r"compras?|comprar", {"quem": "mulher:compras", "fundo": "shopping"}), (r"shopping", {"fundo": "shopping"}), (r"caixa|frente de caixa|pdv", {"tela": "caixa"}), (r"hortifruti|frutas|verduras", {"fundo": "hortifrutiloja"}), (r"acougues?", {"fundo": "acougueloja"}), (r"pizzarias?", {"fundo": "pizzaria"}), (r"hamburguerias?", {"fundo": "hamburgueria"}), (r"sorveterias?", {"fundo": "sorveteria"}),
    (r"cozinheir[oa]s?|chef", {"quem": "mulher:cozinhando", "fundo": "cozinhaindustrial"}), (r"autopecas|pecas de carro", {"fundo": "autopecas"}), (r"impostos?|tributos?|imposto de renda", {"tela": "imposto"}), (r"escritorio de contabilidade", {"fundo": "escritoriodecontador"}), (r"engenheir[oa]s?|engenharia", {"quem": "homem:obra", "fundo": "canteirodeobras"}), (r"arquitet\w+", {"fundo": "arquitetura"}),
    (r"consultoria", {"fundo": "consultoria"}), (r"seguros?|seguradora", {"fundo": "seguradora"}), (r"transportadora|logistica|frete", {"fundo": "centrologistico"}), (r"correios|encomendas?", {"fundo": "correios"}), (r"podcast", {"fundo": "estudiodepodcast"}), (r"musica|show", {"fundo": "showaovivo"}), (r"televisao|jornal", {"fundo": "emissoradetv"}), (r"eletricistas?", {"fundo": "eletricista"}),
    (r"publicacao|post(s|agem)?|instagram|redes sociais", {"tela": "anuncio", "aparelho": "celular"}), (r"cadastros?|formularios?", {"tela": "formulario"}), (r"entregador(es)?|entregar", {"quem": "dupla:entrega", "fundo": "entregas"}), (r"cartao|maquininha", {"quem": "maquinacartao"}),
    # saúde, indústria e ensino
    (r"exames?|tomografia|ressonancia", {"fundo": "tomografia"}), (r"pacientes?|prontuarios?", {"tela": "prontuario"}), (r"medic[oa]s?|doutor(a|es)?", {"quem": "mulher:medico", "fundo": "consultorio"}), (r"emergencia|pronto socorro", {"fundo": "prontosocorro"}), (r"telemedicina", {"fundo": "telemedicina"}), (r"linha de producao|producao", {"fundo": "industria4"}), (r"drones?", {"quem": "drone", "fundo": "centrodedrones"}),
    (r"energia eolica", {"fundo": "parqueeolico"}), (r"universidade|faculdade", {"fundo": "universidade"}), (r"aula online|ensino a distancia|ead", {"fundo": "aulaonline"}), (r"estud(ar|ando|o|antes?)", {"quem": "mulher:estudando", "fundo": "biblioteca"}), (r"formatura|diploma", {"fundo": "formatura"}), (r"livros?|ler|leitura|le", {"quem": "mulher:lendo", "fundo": "biblioteca"}),
    # empresa, ideias e reações
    (r"tarefas?|rotina|repetitiv[oa]s?|checklist", {"tela": "tarefas"}), (r"folha de pagamento|ponto eletronico|controle de ponto", {"tela": "folha"}), (r"papelada|papeis|burocracia", {"fundo": "mundopapelada"}), (r"dinheiro|economiz\w+|investi\w+", {"quem": "homem:dinheiro", "fundo": "mundodinheiro"}), (r"prazos?|cronometro|relogio", {"fundo": "mundotempo"}), (r"metas?|objetivos?", {"fundo": "mundometa"}),
    (r"automat\w+|processos?|integra\w+", {"fundo": "mundoautomacao"}), (r"lanca(r|mento|mos)|comecar|decol\w+", {"fundo": "mundolancamento"}), (r"encontr\w+|procur\w+", {"quem": "mulher:procurando", "fundo": "mundobusca"}), (r"premio|trofeu|campe(ao|oes)", {"fundo": "premiacao"}), (r"conselho|socios?", {"fundo": "conselho"}), (r"call ?center|central de atendimento", {"fundo": "callcenter"}),
    (r"cafe|pausa|descans\w+", {"quem": "mulher:cafe", "fundo": "copa"}), (r"calma|tranquil\w+|paz", {"quem": "mulher:meditando", "fundo": "jardiminteligente"}), (r"forca|forte|poder(oso|osa)?", {"quem": "homem:forte"}), (r"segredo|silencio", {"quem": "mulher:silencio"}), (r"aprovad[oa]s?|cert[oa]|corret[oa]|confere|conferir", {"quem": "homem:aprovado"}), (r"errad[oa]|proibid[oa]|nunca|jamais", {"quem": "mulher:proibido"}),
    (r"am(a|o|ar|amos)|apaixon\w+|carinho", {"quem": "mulher:coracao"}), (r"parabens|aplausos?", {"quem": "homem:aplaudindo"}), (r"realidade virtual|oculos virtuais|metaverso", {"quem": "homem:vr", "fundo": "realidadevirtual"}), (r"impressao 3d|impressora 3d", {"fundo": "estudiode3d"}), (r"explic(a|ar|ando|o)|mostr(a|ar|ando|o)", {"quem": "mulher:apontando"}), (r"ensin(a|o|amos|ando)", {"quem": "dupla:ensinando"}), (r"dan(ca|car|cando)|festa", {"quem": "mulher:dancando"}),
]


def simples(s):
    return re.sub(r"[^\w\s-]", " ", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def pistas(palavras):
    """Lista (primeira, última palavra, trecho, o que mostrar) na ordem da fala."""
    txt, ini = "", []
    for p in palavras:
        ini.append(len(txt))
        txt += simples(p).strip() + " "
    r = []
    for exp, m in MOSTRA:
        for a in re.finditer(rf"\b(?:{exp})\b", txt):
            i = max(k for k, c in enumerate(ini) if c <= a.start())
            f = max(k for k, c in enumerate(ini) if c < a.end())
            if a.group().strip():
                r.append((i, f, a.group().strip(), m))
    # "loja de informática" vale mais que "loja"
    r = [x for x in r if not any(y is not x and y[0] <= x[0] and y[1] >= x[1] and y[1] - y[0] > x[1] - x[0] for y in r)]
    return sorted(r, key=lambda x: (x[0], -x[1]))


def faltou(palavras, cenas):
    """Telas e lugares falados que não aparecem na cena daquela palavra."""
    r = []
    for i, f, t, m in pistas(palavras):
        c = next((c for c in cenas if c["de"] <= i <= c["ate"]), None)
        if not c or ("tela" not in m and not ("fundo" in m and "quem" not in m)):
            continue
        tem = " ".join(str(c.get(k, "")) for k in ("tela", "fundo", "objeto", "quem")) + " ".join(str(x.get("objeto", "")) for x in c.get("itens") or [])
        if not any(str(m[k]) in tem for k in ("tela", "fundo") if k in m):
            r.append(f'{i}: falou "{t}", a cena não mostra ' + " nem ".join(f"{k} {m[k]}" for k in ("tela", "fundo") if k in m))
    return r
