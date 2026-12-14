#!/usr/bin/env python3
"""Coordenadas das empresas de resíduos sem Lat/Lng, pelo endereço (IBGE/CNEFE).

Fonte das coordenadas: Cadastro Nacional de Endereços para Fins Estatísticos (CNEFE),
Censo 2022, do IBGE. Dado público, sem chave de API. Nada vem do Google.
O FTP do IBGE não responde ao GitHub; por isso a ação usa a versão padronizada pelo Ipea
(ipeaGIT/padronizacao_cnefe, a mesma do pacote geocodebr), apontada em CNEFE_IPEA.

Endereço usado: o da Receita (release receita-pr, pelo CNPJ) quando houver; senão o da base.
Cache: coleta/coordenadas-cache.csv (endereço normalizado -> resultado). Um endereço só é
procurado de novo se mudar.

Saída:
  coleta/coordenadas-cnefe.csv  (uma linha por ponto, com a precisão)
  coleta/coordenadas-cnefe-resumo.md
Precisão: "número" (achou rua e número), "número aproximado" (achou a rua e um número a até
30 de distância), "rua" (só a rua), "não achado", "sem número" (endereço sem número).
Só "número" deve ir direto para a planilha; o resto vai para a aba Revisão.
"""
import csv
import difflib
import gzip
import io
import re
import statistics
import sys
import unicodedata
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COLETA = RAIZ / "coleta"
BASE_FTP = ("https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/"
            "Censo_Demografico_2022/Arquivos_CNEFE/CSV/Municipio/41_PR/")
EMPRESA = {"Tratamento/destinação final", "Coleta e transporte", "Cooperativa/associação"}
UA = {"User-Agent": "Desvia/1.0 (https://desvia.eco.br/)"}

ABREV = {"av": "avenida", "r": "rua", "rod": "rodovia", "est": "estrada", "estr": "estrada",
         "tv": "travessa", "trav": "travessa", "al": "alameda", "pc": "praca", "pca": "praca",
         "dr": "doutor", "prof": "professor", "profa": "professora", "pref": "prefeito",
         "eng": "engenheiro", "sen": "senador", "dep": "deputado", "gov": "governador",
         "pres": "presidente", "cel": "coronel", "gal": "general", "gen": "general",
         "sta": "santa", "sto": "santo", "s": "sao", "cap": "capitao", "ten": "tenente",
         "maj": "major", "mal": "marechal", "pe": "padre", "vig": "vigario", "ver": "vereador",
         "jd": "jardim", "pq": "parque", "vl": "vila", "min": "ministro", "arq": "arquiteto"}
TIPOS = {"rua", "avenida", "travessa", "alameda", "estrada", "rodovia", "praca", "via",
         "viela", "largo", "servidao", "acesso", "contorno", "marginal", "ladeira", "beco"}
TITULOS = {"doutor", "professor", "professora", "prefeito", "engenheiro", "senador", "deputado",
           "governador", "presidente", "coronel", "general", "santa", "santo", "sao", "capitao",
           "tenente", "major", "marechal", "padre", "vigario", "vereador", "ministro", "dom",
           "dona", "pioneiro", "pioneira", "arquiteto", "monsenhor", "irma", "frei", "comendador",
           "desembargador", "brigadeiro", "almirante", "sargento", "cabo", "soldado", "nossa",
           "senhora", "de", "da", "do", "das", "dos", "e"}


def sem_acento(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def tokens(s):
    t = re.sub(r"[^a-z0-9 ]", " ", sem_acento(s)).split()
    return [ABREV.get(x, x) for x in t]


def chave_rua(s, sem_titulo=False):
    t = [x for x in tokens(s) if x not in TIPOS]
    if sem_titulo:
        t = [x for x in t if x not in TITULOS]
    return " ".join(t)


def partes_endereco(end):
    """'Rua X, 123, Bairro' -> ('Rua X', 123). Número None se não houver."""
    p = [x.strip() for x in (end or "").split(",")]
    if not p or not p[0]:
        return "", None
    rua, num = p[0], None
    m = re.search(r"\b(\d{1,5})\b", rua)  # "Rua X 123" sem vírgula
    if len(p) > 1:
        m2 = re.match(r"^(?:n[ºo°.]?\s*)?(\d{1,5})\b", p[1], re.I)
        if m2 and not re.match(r"^km\b", p[1], re.I):
            num = int(m2.group(1))
    elif m and m.end() == len(rua):
        num = int(m.group(1))
        rua = rua[:m.start()].strip()
    return rua, num


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs += [v for k, v in attrs if k == "href" and v]


def baixar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def arquivos_pr():
    html = baixar(BASE_FTP).decode("latin-1")
    p = Links()
    p.feed(html)
    return [h for h in p.hrefs if h.lower().endswith(".zip")]


def arquivo_da_cidade(lista, cidade):
    alvo = re.sub(r"[^a-z]", "", sem_acento(cidade))
    for h in lista:
        nome = re.sub(r"[^a-z]", "", sem_acento(re.sub(r"^\d+_?", "", Path(h).stem)))
        if nome == alvo:
            return h
    return None


def ler_cnefe(conteudo_zip):
    """-> {chave_rua: {"ruas": set, "nums": {num: [(lat,lng,cep)]}, "todos": [(lat,lng,cep)]}}"""
    z = zipfile.ZipFile(io.BytesIO(conteudo_zip))
    nome = next(n for n in z.namelist() if n.lower().endswith(".csv"))
    ruas = {}
    with z.open(nome) as f:
        cab = f.readline()
        try:
            cab = cab.decode("utf-8")
            enc = "utf-8"
        except UnicodeDecodeError:
            cab = cab.decode("latin-1")
            enc = "latin-1"
        sep = ";" if cab.count(";") > cab.count(",") else ","
        col = [c.strip().strip('"').upper() for c in cab.strip().split(sep)]
        i = {c: n for n, c in enumerate(col)}
        precisa = ["NOM_SEGLOGR", "NUM_ENDERECO", "LATITUDE", "LONGITUDE"]
        if not all(c in i for c in precisa):
            sys.exit(f"Colunas do CNEFE mudaram: {col}")
        txt = io.TextIOWrapper(f, encoding=enc, errors="replace", newline="")
        for linha in csv.reader(txt, delimiter=sep):
            try:
                lat = float(linha[i["LATITUDE"]].replace(",", "."))
                lng = float(linha[i["LONGITUDE"]].replace(",", "."))
            except (ValueError, IndexError):
                continue
            nomer = linha[i["NOM_SEGLOGR"]]
            titulo = linha[i["NOM_TITULO_SEGLOGR"]] if "NOM_TITULO_SEGLOGR" in i else ""
            cep = linha[i["CEP"]] if "CEP" in i else ""
            num = re.sub(r"\D", "", linha[i["NUM_ENDERECO"]] or "")
            num = int(num) if num and num != "0" else None
            for k in {chave_rua(f"{titulo} {nomer}"), chave_rua(nomer), chave_rua(nomer, True)}:
                if not k:
                    continue
                d = ruas.setdefault(k, {"nome": f"{titulo} {nomer}".strip(), "nums": {}, "todos": []})
                d["todos"].append((lat, lng, cep))
                if num:
                    d["nums"].setdefault(num, []).append((lat, lng, cep))
    return ruas


CODIGOS = {"Londrina": 4113700, "Maringá": 4115200, "Apucarana": 4101408, "Arapongas": 4101507,
           "Rolândia": 4122404, "Cambé": 4103701, "Cambira": 4103958, "Ibiporã": 4109807,
           "Mandaguari": 4114203, "Jandaia do Sul": 4111803, "Marialva": 4114807, "Sarandi": 4126256}


def _col(cols, *opcoes):
    for o in opcoes:
        for c in cols:
            if c.lower() == o:
                return c
    for o in opcoes:
        for c in cols:
            if o in c.lower():
                return c
    return None


def ler_ipea(pasta, cidade):
    """CNEFE padronizado pelo Ipea (ipeaGIT/padronizacao_cnefe, base do pacote geocodebr)."""
    import duckdb
    arqs = sorted(Path(pasta).glob("*.parquet"))
    arq = next((a for a in arqs if "numero_cep" in a.name), None) or next((a for a in arqs if "numero" in a.name), None)
    if not arq:
        sys.exit(f"Arquivo do Ipea não encontrado em {pasta}: {[a.name for a in arqs]}")
    con = duckdb.connect()
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{arq}')").fetchall()]
    cm = _col(cols, "code_muni", "cod_municipio", "municipio")
    cl = _col(cols, "logradouro", "nom_seglogr")
    cn = _col(cols, "numero", "num_endereco")
    cc = _col(cols, "cep")
    clat = _col(cols, "lat", "latitude")
    clon = _col(cols, "lon", "longitude", "lng")
    if not all([cm, cl, cn, clat, clon]):
        sys.exit(f"Colunas do arquivo do Ipea mudaram: {cols}")
    if not getattr(ler_ipea, "_mostrou", False):
        print(f"  Ipea: {arq.name}; colunas {cols}")
        ler_ipea._mostrou = True
    cod = CODIGOS.get(cidade)
    tipo = con.execute(f"SELECT typeof({cm}) FROM read_parquet('{arq}') LIMIT 1").fetchone()[0]
    filtro = f"{cm} = {cod}" if "INT" in tipo.upper() or "DOUBLE" in tipo.upper() else f"CAST({cm} AS VARCHAR) LIKE '{cod}%' OR upper({cm}) = '{sem_acento(cidade).upper()}'"
    sel = f"SELECT {cl}, {cn}, {cc if cc else 'NULL'}, {clat}, {clon} FROM read_parquet('{arq}') WHERE {filtro}"
    ruas = {}
    for log, num, cep, lat, lng in con.execute(sel).fetchall():
        if lat is None or lng is None:
            continue
        try:
            num = int(re.sub(r"\D", "", str(num))) if num not in (None, "") else None
        except ValueError:
            num = None
        cep = re.sub(r"\D", "", str(cep or ""))
        for k in {chave_rua(str(log)), chave_rua(str(log), True)}:
            if not k:
                continue
            d = ruas.setdefault(k, {"nome": str(log), "nums": {}, "todos": []})
            d["todos"].append((float(lat), float(lng), cep))
            if num:
                d["nums"].setdefault(num, []).append((float(lat), float(lng), cep))
    return ruas


def mediana(pts):
    return round(statistics.median(p[0] for p in pts), 6), round(statistics.median(p[1] for p in pts), 6)


def procurar(ruas, rua, num, cep):
    if not rua:
        return None
    cands = [chave_rua(rua), chave_rua(rua, True)]
    d = next((ruas[k] for k in cands if k and k in ruas), None)
    if not d:
        alvo = chave_rua(rua)
        perto = difflib.get_close_matches(alvo, list(ruas), n=1, cutoff=0.9) if alvo else []
        d = ruas[perto[0]] if perto else None
    if not d:
        return {"Precisão": "não achado"}
    todos = d["todos"]
    if cep:
        com_cep = [p for p in todos if p[2] == cep]
        if com_cep:
            todos = com_cep
    if num and num in d["nums"]:
        pts = d["nums"][num]
        if cep and any(p[2] == cep for p in pts):
            pts = [p for p in pts if p[2] == cep]
        lat, lng = mediana(pts)
        return {"Precisão": "número", "Lat": lat, "Lng": lng, "Rua no CNEFE": d["nome"], "Nº no CNEFE": num,
                "Registros": len(pts)}
    if num and d["nums"]:
        prox = min(d["nums"], key=lambda n: abs(n - num))
        if abs(prox - num) <= 30:
            lat, lng = mediana(d["nums"][prox])
            return {"Precisão": "número aproximado", "Lat": lat, "Lng": lng, "Rua no CNEFE": d["nome"],
                    "Nº no CNEFE": prox, "Registros": len(d["nums"][prox])}
    lat, lng = mediana(todos)
    return {"Precisão": "rua" if num else "sem número", "Lat": lat, "Lng": lng, "Rua no CNEFE": d["nome"],
            "Registros": len(todos)}


def receita_por_cnpj():
    """Endereço e CEP da Receita (release receita-pr), se o arquivo estiver baixado."""
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if not p or not p.exists():
        return {}
    out = {}
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["cnpj"]] = (r["endereco"].title(), r["cep"], r["municipio"])
    return out


def main():
    pontos = list(csv.DictReader(open(RAIZ / "dados/pontos.csv", encoding="utf-8")))
    alvo = [p for p in pontos if p["Tipo de ponto"] in EMPRESA and not p["Lat"].strip()
            and not p.get("Situação", "").strip() and p["Município sede"].strip()]
    rec = receita_por_cnpj()
    cache_p = COLETA / "coordenadas-cache.csv"
    cache = {}
    if cache_p.exists():
        for r in csv.DictReader(open(cache_p, encoding="utf-8")):
            cache[r["chave"]] = r
    cidades = sorted({p["Município sede"] for p in alvo})
    import os
    pasta_ipea = os.environ.get("CNEFE_IPEA")
    lista = [] if pasta_ipea else arquivos_pr()
    print(f"{len(alvo)} pontos sem coordenada em {len(cidades)} cidades; fonte: {'Ipea' if pasta_ipea else 'IBGE'}")
    saida, por_cidade = [], {}
    for cid in cidades:
        do_cid = [p for p in alvo if p["Município sede"] == cid]
        ruas = None
        for p in do_cid:
            c = re.sub(r"\D", "", p["CNPJ"])
            end, cep, origem = p["Endereço"], "", "base"
            if c in rec and rec[c][0]:
                end, cep, origem = rec[c][0], rec[c][1], "Receita"
            rua, num = partes_endereco(end)
            chave = f"{sem_acento(cid)}|{chave_rua(rua)}|{num or ''}|{cep}"
            if chave in cache:
                res = {k: cache[chave].get(k, "") for k in ("Precisão", "Lat", "Lng", "Rua no CNEFE", "Nº no CNEFE", "Registros")}
            else:
                if ruas is None and pasta_ipea:
                    ruas = ler_ipea(pasta_ipea, cid)
                    print(f"  {cid}: {len(ruas)} nomes de rua no CNEFE (Ipea)")
                if ruas is None:
                    h = arquivo_da_cidade(lista, cid)
                    if not h:
                        print(f"  {cid}: arquivo do CNEFE não encontrado")
                        ruas = {}
                    else:
                        url = h if h.startswith("http") else BASE_FTP + h.split("/")[-1]
                        ruas = ler_cnefe(baixar(url))
                        print(f"  {cid}: {len(ruas)} nomes de rua no CNEFE")
                res = procurar(ruas, rua, num, cep) if ruas else {"Precisão": "não achado"}
                if rua and ruas:
                    cache[chave] = {"chave": chave, **res}
            if not rua:
                res = {"Precisão": "sem endereço"}
            linha = {"ID": p["ID"], "Nome": p["Nome"], "Município": cid, "Endereço usado": end,
                     "Origem do endereço": origem, "CEP": cep, "Lat": "", "Lng": "", "Precisão": "",
                     "Rua no CNEFE": "", "Nº no CNEFE": "", "Registros": ""}
            linha.update({k: v for k, v in res.items() if k in linha})
            saida.append(linha)
            por_cidade.setdefault(cid, {}).setdefault(linha["Precisão"], 0)
            por_cidade[cid][linha["Precisão"]] += 1
    campos = list(saida[0].keys()) if saida else ["ID"]
    with open(COLETA / "coordenadas-cnefe.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(saida)
    with open(cache_p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["chave", "Precisão", "Lat", "Lng", "Rua no CNEFE", "Nº no CNEFE", "Registros"])
        w.writeheader()
        w.writerows(cache.values())
    tot = {}
    for d in por_cidade.values():
        for k, v in d.items():
            tot[k] = tot.get(k, 0) + v
    ordem = ["número", "número aproximado", "rua", "sem número", "não achado", "sem endereço"]
    md = ["# Coordenadas pelo endereço (IBGE/CNEFE)", "",
          f"{len(saida)} empresas de resíduos sem coordenada.", "",
          "| Cidade | " + " | ".join(ordem) + " |", "|---|" + "---|" * len(ordem)]
    for cid, d in sorted(por_cidade.items()):
        md.append(f"| {cid} | " + " | ".join(str(d.get(k, 0)) for k in ordem) + " |")
    md.append("| **Total** | " + " | ".join(str(tot.get(k, 0)) for k in ordem) + " |")
    (COLETA / "coordenadas-cnefe-resumo.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
