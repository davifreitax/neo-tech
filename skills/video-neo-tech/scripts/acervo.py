#!/usr/bin/env python3
"""Acervo de imagens: aparelhos e símbolos em 3D, cenários, fundos animados e fotos. A imagem nasce de uma semente própria de cada vídeo, então não se repete.

    python acervo.py lista [historico.json]            tudo o que existe; com o histórico, marca o que já saiu
    python acervo.py simbolos robot chat money         procura símbolos (palavras em inglês)
    python acervo.py ver saida.jpg robot notebook datacenter ondas     mostra como ficam
    python acervo.py fotos historico.json              fotos prontas que ainda não foram usadas
"""
import base64
import datetime
import io
import json
import pathlib
import re
import sys

from comum import ATIVOS, dado, navegador, precisa

APELIDOS = {"all-in-one": "allinone", "ar-condicionado": "split", "camera-bullet": "cambullet", "camera-dome": "camdome", "camera-movel": "camptz", "computador": "pc", "computador-compacto": "mini", "copiadora": "multifuncional", "gravador": "nvr", "leitor-acesso": "leitor", "mesa-trabalho": "mesa", "mini-pc": "minipc", "monitores": "monitorduplo", "patch-panel": "patch24", "ponto-rede": "rj45", "quadro-comando": "comando", "quadro-eletrico": "quadro", "rack": "rack42", "rack-parede": "rack12", "relogio-ponto": "ponto", "sala-reuniao": "reuniao", "servidor": "servidor2u", "servidor-torre": "servidortorre", "switch": "switch24", "switch-mesa": "switch8", "wifi-parede": "apparede", "wifi-teto": "ap"}
CENARIOS = {"datacenter": "corredor de racks", "rack": "rack de perto", "portas": "macro de portas e cabos de rede", "mesa": "mesa de trabalho", "bancada": "bancada de assistência", "sala": "sala de reunião", "teto": "teto com luz, Wi-Fi e câmeras", "eletrica": "quadros elétricos", "simbolos": "campo com os símbolos do vídeo", "blocos": "relevo abstrato de blocos", "cinema": "cinema visto da plateia", "cidade": "cidade à noite", "oficina": "armadura NEO se montando", "assistente": "robô NEO trabalhando na mesa"}
LISTAS = json.loads((ATIVOS / "listas.json").read_text(encoding="utf-8"))
AMBIENTES = LISTAS["ambientes"]  # salas e lugares feitos com o motor do NEO Planner
CENARIOS.update({k: k for k in AMBIENTES})
PROJETO = (".neo", ".dfp")
PESSOA = re.compile(r"(homem|mulher|dupla)\d*:")
ANIMADOS = ("ondas", "conexoes", "piso", "circuito", "pontos", "hexagonos", "chuva", "relevo", "feixes", "orbitas")
NEUTROS = (*ANIMADOS, "blocos", "simbolos")  # combinam com qualquer assunto


def simbolos():
    return json.loads((ATIVOS / "simbolos.json").read_text(encoding="utf-8"))


def historico(arq):
    arq = pathlib.Path(arq)
    return json.loads(arq.read_text(encoding="utf-8")) if arq.is_file() else {"videos": []}


class Acervo:
    def __init__(self, nav, base, semente, arq=None):
        self.base, self.semente, self.arq = pathlib.Path(base), semente, arq
        self.outros = [v for v in (historico(arq)["videos"] if arq else []) if v["semente"] != semente]
        self.uso = {"imagens": [], "fundos": [], "fotos": []}
        self.pronto, self.sim, self.vez, self.lote, self.lotes, self.pessoas = {}, simbolos(), 0, 0, {}, {}
        self.pg = nav.new_page()
        self.pg.set_content("<body></body>")
        self.pg.add_script_tag(path=str(ATIVOS / "estudio.js"))
        self.modelos = self.pg.evaluate("estudio.APARELHOS")

    def junta(self, q, ciclo=False):
        self.lote += 1
        k = f"{'p' if ciclo else 'q'}{self.lote}"
        self.lotes[k] = q
        return k

    def quadros(self, n, busto=False):
        return self.junta(self.gente(n, busto), True) if PESSOA.match(n) else self.junta(self.giro(n))

    def _anota(self, tipo, n):
        if n not in self.uso[tipo]:
            self.uso[tipo].append(n)

    def confere(self, f):
        q, t = f.get("quem"), f.get("tela")
        if t and t not in LISTAS["telas"]:
            raise SystemExit(f'Tela "{t}" não existe. Há: {", ".join(LISTAS["telas"])}.')
        if t and q and q not in ("homem", "mulher") and not re.fullmatch(r"(homem|mulher)\d*", q):
            raise SystemExit('Com "tela", use em "quem" só "homem" ou "mulher": a pessoa aparece de costas, usando o computador.')
        if q and not t:
            if PESSOA.match(q):
                quem, _, acao = q.partition(":")
                if acao not in LISTAS["duplas" if quem.startswith("dupla") else "acoes"]:
                    raise SystemExit(f'Não existe "{q}".')
            elif APELIDOS.get(q, q) not in self.modelos:
                raise SystemExit(f'"{q}" não é pessoa, robô nem objeto do acervo. Símbolo vai em "destaque".')
            f["quem"] = APELIDOS.get(q, q)
        if not q and not t:
            raise SystemExit('Cena "acao" precisa de "quem" ou "tela".')

    def gente(self, n, busto=False):
        """Quadros de uma pessoa em ação (ciclo de 2 s). "homem" e "mulher" têm a mesma aparência no vídeo todo; "homem2" é outro."""
        quem, _, acao = n.partition(":")
        lista = LISTAS["duplas"] if quem.startswith("dupla") else LISTAS["acoes"]
        if acao not in lista:
            raise SystemExit(f'Não existe "{n}". Para {quem}: {", ".join(lista)}.')
        self._anota("imagens", n)
        busto = busto and not quem.startswith("dupla") and acao not in ("digitando", "atendendo", "cansado", "correndo", "andando", "atrasado", "carregando", "pulando")
        if (n, busto) not in self.pessoas:
            self.pessoas[n, busto] = self.pg.evaluate("o => estudio.gente(o)", {"nome": n, "semente": self.semente, "busto": busto, **({"w": 840, "h": 640} if busto else {})})
        return self.pessoas[n, busto]

    def svg(self, n):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">{self.sim[n][1]}</svg>'

    def imagem(self, n):
        """Arquivo da pasta do vídeo, aparelho ou símbolo, nesta ordem."""
        for p in (self.base / n, pathlib.Path(n)):
            if p.is_file():
                return dado(p)
        if PESSOA.match(n):
            return self.gente(n, True)[7]
        n = APELIDOS.get(n, n)
        if n in self.pronto:
            return self.pronto[n]
        if n in self.modelos:
            u = self.pg.evaluate("o => estudio.objeto(o)", {"nome": n, "semente": self.semente})
        elif n in self.sim:
            u = self.pg.evaluate("o => estudio.icone(o)", {"svg": self.svg(n), "semente": n + self.semente})
        else:
            perto = [k for k in self.sim if n.split("-")[0] in k][:12]
            raise SystemExit(f'Não achei "{n}". Parecidos: {", ".join(perto) or "nenhum"}. Procure com: python acervo.py simbolos palavra')
        self._anota("imagens", n)
        self.pronto[n] = u
        return u

    def giro(self, n):
        """Quadros do objeto girando; arquivo do vídeo fica parado."""
        n = APELIDOS.get(n, n)
        if (self.base / n).is_file() or not (n in self.modelos or n in self.sim):
            return [self.imagem(n)]
        self._anota("imagens", n)
        self.pronto.setdefault(n, None)
        o = {"nome": n, "semente": self.semente} if n in self.modelos else {"svg": self.svg(n), "semente": n + self.semente}
        q = self.pg.evaluate("o => estudio.giro(o)", o)
        self.pronto[n] = q[len(q) // 2]
        return q

    def foto(self, n):
        """Foto da pasta do vídeo ou uma das prontas, que só valem para um vídeo."""
        for p in (self.base / n, pathlib.Path(n)):
            if p.is_file():
                return dado(p)
        p = ATIVOS / "fotos" / n
        if not p.is_file():
            raise SystemExit(f"Não achei a foto {n}. Veja as livres com: python acervo.py fotos historico.json")
        ja = next((v["nome"] for v in self.outros if n in v["fotos"]), None)
        if ja:
            raise SystemExit(f'A foto {n} já saiu no vídeo "{ja}". Use outra, um cenário ou busque com fotos.py.')
        self._anota("fotos", n)
        return dado(p)

    def fundo(self, n=None, claro=False, seg=0, nitido=False, previa=False, foco=None):
        """Devolve (tipo, valor): animado ou imagem. Sem nome, sorteia o que está há mais tempo sem aparecer."""
        if foco:
            self.confere(foco)
            if not n:
                n = min(("escritorio", "equipe", "coworking", "startup", "recepcao", "financeiro", "atendimento", "inovacao", "vendas", "marketing"), key=lambda x: (x in self.uso["fundos"], {y: k for k, v in enumerate(self.outros) for y in v["fundos"]}.get(x, -1)))
            if n.partition(":")[0] not in AMBIENTES and not n.endswith(PROJETO) or ":" in n:
                raise SystemExit(f'Cena "acao" precisa de um ambiente em "fundo"; "{n}" não serve.')
        if not n:
            op = [x for x in (ANIMADOS if claro else NEUTROS) if x not in self.uso["fundos"]] or list(ANIMADOS)
            if not self.pronto:
                op = [x for x in op if x != "simbolos"]
            ult = {x: k for k, v in enumerate(self.outros) for x in v["fundos"]}
            import random
            random.Random(self.semente + str(self.vez)).shuffle(op)
            n = min(op, key=lambda x: ult.get(x, -1))
        self.vez += 1
        self._anota("fundos", n)
        if n in ANIMADOS:
            return "animado", n
        base, _, vista = n.partition(":")
        if vista not in ("", "maquete"):
            raise SystemExit(f'Vista desconhecida em "{n}". Use "{base}" ou "{base}:maquete".')
        if base in CENARIOS or base.endswith(PROJETO):
            if vista and not (base in AMBIENTES or base.endswith(PROJETO)):
                raise SystemExit(f'"{base}" não tem maquete. Têm: os ambientes e os projetos .neo.')
            if claro:
                raise SystemExit(f'O fundo "{n}" é escuro. No tom claro use: {", ".join(ANIMADOS)}.')
            sv = [self.svg(x) for x in self.uso["imagens"] if x in self.sim]
            sv = (sv + [self.svg(x) for x in ("cpu", "cloud", "gear", "wifi-high", "code", "lightning")])[:9]
            extra = {"vista": vista or "dentro", "seg": seg or 3}
            if base.endswith(PROJETO):
                arq = next((p for p in (self.base / base, pathlib.Path(base)) if p.is_file()), None)
                if not arq:
                    raise SystemExit(f"Não achei o projeto {base} na pasta do vídeo.")
                extra["projeto"] = arq.read_text(encoding="utf-8")
            if foco:
                extra["foco"] = {**foco, "semente": self.semente}
                for x in filter(None, (foco.get("quem"), foco.get("tela") and f'tela:{foco["tela"]}')):
                    self._anota("imagens", x)
            o = {**extra, "nome": base, "semente": f"{self.semente}{self.vez}", "svgs": sv}
            if seg:  # filmado: a cena em destaque tem todos os quadros; a que fica escurecida atrás do texto, metade
                fps = 6 if previa else 30 if nitido else 15
                w, h = (720, 1280) if nitido and not previa else (540, 960)
                return "filme", self.pg.evaluate("o => estudio.filme(o)", {**o, "n": max(8, round(seg * fps)), "w": w, "h": h})
            return "imagem", self.pg.evaluate("o => estudio.cenario(o)", o)
        self.uso["fundos"].remove(n)
        return "imagem", self.foto(n)

    def avisos(self):
        velhos = {x: v["nome"] for v in self.outros[-4:] for x in v["imagens"]}
        rep = [f'{x} ("{velhos[x]}")' for x in self.uso["imagens"] if x in velhos]
        fv = {x: v["nome"] for v in self.outros[-8:] for x in v["fundos"] if x.split(":")[0] in AMBIENTES}
        rep += [f'{x} ("{fv[x]}")' for x in self.uso["fundos"] if x in fv]
        return f"Aviso: apareceram em vídeo recente, agora em outro ângulo: {', '.join(rep)}. Troque se houver outra opção." if rep else ""

    def guarda(self, nome):
        if self.arq:
            h = {"videos": [*self.outros, {"nome": nome, "data": datetime.date.today().isoformat(), "semente": self.semente, **self.uso}]}
            pathlib.Path(self.arq).write_text(json.dumps(h, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "simbolos":
        s = simbolos()
        for q in a[1:]:
            r = sorted((k for k in s if q in k or q in s[k][0].split()), key=lambda k: (q not in k.split("-"), len(k)))
            print(f"{q}: {', '.join(r[:30]) or 'nada, tente um sinônimo em inglês'}")
    elif a[0] == "fotos":
        ja = {x for v in historico(a[1])["videos"] for x in v["fotos"]} if len(a) > 1 else set()
        print(", ".join(sorted(p.name for p in (ATIVOS / "fotos").iterdir() if p.name not in ja)) or "Todas já foram usadas.")
    elif a[0] in ("lista", "aparelhos", "ver"):
        precisa("playwright")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = navegador(p)
            ac = Acervo(b, ".", str(datetime.datetime.now()))
            if a[0] != "ver":
                novos = {x for v in LISTAS["objetos"].values() for x in v}
                ja = {x.partition(":")[0]: k for k, v in enumerate(historico(a[1])["videos"][-12:]) for x in v["fundos"]} if len(a) > 1 else {}
                print("AMBIENTES (fundo)" + (", com * nos usados nos últimos 12 vídeos" if ja else ""))
                for g, l in LISTAS["grupos"].items():
                    print(f"  {g}: " + ", ".join(x + "*" * (x in ja) for x in l))
                print("OBJETOS (quem em acao, objeto nos cartões)\n  Escritório, rede e gerais: " + ", ".join(x for x in ac.modelos if x not in novos))
                for g, l in LISTAS["objetos"].items():
                    print(f"  {g}: " + ", ".join(l))
                print("PESSOAS (homem:, mulher:): " + ", ".join(LISTAS["acoes"]) + "\nDUPLAS (dupla:): " + ", ".join(LISTAS["duplas"]) + "\nTELAS (tela): " + ", ".join(LISTAS["telas"]) + "\nCENÁRIOS: " + "; ".join(f"{k} ({v})" for k, v in CENARIOS.items() if k not in AMBIENTES) + "\nFUNDOS ANIMADOS: " + ", ".join(ANIMADOS))
                if len(a) > 1:
                    vs = historico(a[1])["videos"]
                    print("\nJá usados: " + "; ".join(f'{v["nome"]}: {", ".join(v["fundos"] + v["imagens"])}' for v in vs[-12:]))
                return
            I = precisa("PIL.Image", "pillow")
            f = I.new("RGB", (330 * min(5, len(a) - 2), 330 * -(-(len(a) - 2) // 5)), (12, 26, 120))
            for k, n in enumerate(a[2:]):
                if n in ANIMADOS:
                    continue
                u = ac.fundo(n)[1] if n.split(":")[0] in CENARIOS or n.split(":")[0].endswith(PROJETO) else ac.imagem(n)
                x = I.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA")
                x.thumbnail((320, 320))
                f.paste(x, (k % 5 * 330 + (330 - x.width) // 2, k // 5 * 330 + (330 - x.height) // 2), x)
            f.save(a[1])
            print(f"Olhe {a[1]}")


if __name__ == "__main__":
    main()
