#!/usr/bin/env python3
"""Procura sessões com lugares juntos no ingresso.com. Só consulta: não reserva nem compra.

Exemplo:
  python3 ingressos.py --cidade "Curitiba" --filme vingadores-doutor-destino \
      --data 2026-12-16 --depois 19:00 --lugares 4 --audio dublado
"""
import argparse
import concurrent.futures as cf
import datetime
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

CONTEUDO = "https://api-content.ingresso.com/v0"
VENDA = "https://api.ingresso.com/v1"
POLTRONAS = {"regular", "vip"}  # fora: PCD, acompanhante, obeso, namoradeira etc.


def baixar(url, tentativas=2):
    for n in range(tentativas):
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(pedido, timeout=30) as resposta:
                return json.load(resposta)
        except urllib.error.HTTPError as erro:
            if erro.code < 500 or n == tentativas - 1:
                raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if n == tentativas - 1:
                raise
        time.sleep(1)


def apelido(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")


def achar_cidade(nome):
    try:
        return baixar(f"{CONTEUDO}/states/city/name/{apelido(nome)}")
    except urllib.error.HTTPError:
        sys.exit(f"Cidade não encontrada: {nome}")


def achar_filme(termo, cidade_id):
    chave = apelido(termo)
    try:
        return baixar(f"{CONTEUDO}/events/url-key/{chave}?partnership=home")
    except urllib.error.HTTPError:
        pass
    lista = baixar(f"{CONTEUDO}/events/city/{cidade_id}/partnership/home")["items"]
    achados = [f for f in lista if chave in apelido(f["title"])]
    if len(achados) == 1:
        return achados[0]
    opcoes = "\n".join(f"  {f['urlKey']}  ({f['title']})" for f in (achados or lista))
    sys.exit(f"Não sei qual filme é '{termo}'. Use um destes em --filme:\n{opcoes}")


def listar_sessoes(cidade_id, filme_id, data):
    url = f"{CONTEUDO}/sessions/city/{cidade_id}/event/{filme_id}/partnership/home/groupBy/sessionType?date={data}"
    try:
        dias = baixar(url)
    except urllib.error.HTTPError as erro:
        if erro.code == 404:
            return []
        raise
    return [(cinema, sessao)
            for dia in dias for cinema in dia["theaters"]
            for grupo in cinema["sessionTypes"] for sessao in grupo["sessions"]]


def passa_no_filtro(sessao, args):
    formatos = {apelido(t) for t in sessao["type"]}
    if args.depois and sessao["time"] < args.depois and not eh_madrugada(sessao):
        return False
    if args.antes and (sessao["time"] > args.antes or eh_madrugada(sessao)):
        return False
    if args.audio != "qualquer" and args.audio not in formatos:
        return False
    return sessao.get("hasSeatSelection", True)


def eh_madrugada(sessao):
    """O site lista 00:01 no dia anterior: conta como 'depois' de qualquer horário da noite."""
    return sessao["time"] < "05:00"


def formas(quantos):
    """Desenhos aceitos, como deslocamentos (fileira, coluna)."""
    resultado = [("em fila", [(0, c) for c in range(quantos)])]
    if quantos >= 4 and quantos % 2 == 0:
        meio = quantos // 2
        resultado.append((f"{meio}+{meio}", [(f, c) for f in (0, 1) for c in range(meio)]))
    return resultado


def melhores_blocos(mapa, quantos):
    assentos = [a for linha in mapa["lines"] for a in linha["seats"]]
    if not assentos:
        raise ValueError("mapa vazio")
    linhas = sorted({a["line"] for a in assentos})
    colunas = [a["column"] for a in assentos]
    meio, largura = (min(colunas) + max(colunas)) / 2, (max(colunas) - min(colunas)) or 1
    letra = {a["line"]: re.sub(r"[^A-Za-z]", "", a["label"]).upper() for a in assentos}
    # A fileira A fica junto da tela.
    a_embaixo = letra[linhas[0]] >= letra[linhas[-1]]
    livres = {(a["line"], a["column"]): a for a in assentos
              if a["status"] == "Available" and a["type"].lower() in POLTRONAS}
    blocos = {}
    for linha, coluna in livres:
        for nome, forma in formas(quantos):
            posicoes = [(linha + f, coluna + c) for f, c in forma]
            if not all(p in livres for p in posicoes):
                continue
            altura = sum(linhas.index(p[0]) for p in posicoes) / quantos / max(len(linhas) - 1, 1)
            fundo = 1 - altura if a_embaixo else altura  # 0 = colado na tela
            lado = abs(sum(p[1] for p in posicoes) / quantos - meio) / (largura / 2)
            nota = round(100 - abs(fundo - 0.65) * 90 - lado * 45 - (30 if fundo < 0.3 else 0))
            if nome not in blocos or nota > blocos[nome]["nota"]:
                lugares = [livres[p]["label"].replace(" ", "") for p in posicoes]
                blocos[nome] = {"forma": nome, "nota": nota, "lugares": lugares}
    return sorted(blocos.values(), key=lambda b: -b["nota"]), len(livres)


def analisar(par, quantos):
    cinema, sessao = par
    item = {
        "hora": sessao["time"], "cinema": cinema["name"].strip(), "bairro": cinema.get("neighborhood"),
        "sala": sessao.get("room"), "formato": " ".join(sessao["type"]), "id": sessao["id"], "setor": sessao["defaultSector"], "aviso": sessao.get("midnightMessage"),
        "link": sessao["siteURL"],
    }
    try:
        mapa = baixar(f"{VENDA}/sessions/{sessao['id']}/sections/{sessao['defaultSector']}/seats")
        item["blocos"], item["livres"] = melhores_blocos(mapa, quantos)
    except Exception as erro:  # uma sessão com problema não derruba a busca
        item["erro"] = str(erro)
    return item


def precos(item):
    """Inteira e meia com taxa. O preço da lista de sessões nem sempre bate com o do ingresso."""
    try:
        ingressos = baixar(f"{VENDA}/sessions/{item['id']}/sections/{item['setor']}/tickets")["default"]
    except Exception:
        ingressos = []
    total = {t["name"].strip().lower(): t["total"] for t in ingressos}
    return total.get("inteira"), total.get("meia")


def reais(valor):
    return "?" if valor is None else f"R$ {valor:.2f}".replace(".", ",")


def argumentos():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cidade", required=True)
    p.add_argument("--filme", required=True, help="nome ou o trecho do link: ingresso.com/filme/<trecho>")
    p.add_argument("--data", required=True, type=datetime.date.fromisoformat, help="AAAA-MM-DD")
    p.add_argument("--depois", help="HH:MM (mantém as sessões da madrugada)")
    p.add_argument("--antes", help="HH:MM")
    p.add_argument("--lugares", type=int, default=2, choices=range(1, 11), metavar="1-10")
    p.add_argument("--audio", choices=["dublado", "legendado", "qualquer"], default="qualquer")
    p.add_argument("--top", type=int, default=6)
    p.add_argument("--json", action="store_true", help="saída em JSON")
    args = p.parse_args()
    for nome in ("depois", "antes"):
        valor = getattr(args, nome)
        if valor:
            try:
                setattr(args, nome, datetime.datetime.strptime(valor, "%H:%M").strftime("%H:%M"))
            except ValueError:
                p.error(f"--{nome} precisa ser HH:MM")
    return args


def main():
    args = argumentos()
    cidade = achar_cidade(args.cidade)
    filme = achar_filme(args.filme, cidade["id"])
    sessoes = [par for par in listar_sessoes(cidade["id"], filme["id"], args.data)
               if passa_no_filtro(par[1], args)]
    with cf.ThreadPoolExecutor(6) as fila:
        itens = list(fila.map(lambda par: analisar(par, args.lugares), sessoes))
    com_lugar = sorted((i for i in itens if i.get("blocos")), key=lambda i: -i["blocos"][0]["nota"])
    melhores = com_lugar[:args.top]
    for item in melhores:
        item["inteira"], item["meia"] = precos(item)
    falhas = sum("erro" in i for i in itens)
    resumo = {"cidade": cidade["name"], "filme": filme["title"], "data": str(args.data),
              "sessoes_verificadas": len(itens), "com_lugar": len(com_lugar), "falhas": falhas}

    if args.json:
        print(json.dumps({**resumo, "melhores": melhores}, ensure_ascii=False, indent=2))
        return
    print(f"{resumo['filme']} | {resumo['cidade']} | {args.data.strftime('%d/%m/%Y')}")
    print(f"{len(itens)} sessões verificadas, {len(com_lugar)} com {args.lugares} lugar(es) juntos, "
          f"{falhas} não carregaram.\n")
    for n, item in enumerate(melhores, 1):
        print(f"{n}. {item['hora']}  {item['cinema']} ({item['bairro']}), {item['sala']}, {item['formato']}")
        for bloco in item["blocos"]:
            print(f"   {bloco['forma']}: {', '.join(bloco['lugares'])}")
        print(f"   cada um: inteira {reais(item['inteira'])}, meia {reais(item['meia'])}")
        if item["aviso"]:
            print(f"   atenção: {item['aviso'].replace(' Deseja continuar?', '')}")
        print(f"   {item['link']}\n")


if __name__ == "__main__":
    main()
