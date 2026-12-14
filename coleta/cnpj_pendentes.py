"""Acha o CNPJ dos pontos da base que estão sem CNPJ e confere a licença no IAT.

Por que existe: o arquivo mensal "receita-pr" só guarda empresas com atividade de resíduo,
então farmácia, mercado e loja (pontos de entrega) e empresas de resíduo que entraram com outro
nome ficam sem CNPJ. Aqui baixamos os dados abertos do CNPJ do mês, guardamos TODAS as empresas
das cidades do Desvia e cruzamos com a base por endereço (rua + número) e nome.

Uso (na ação do GitHub "CNPJ dos pontos sem CNPJ"):
    python3 coleta/cnpj_pendentes.py
Grava coleta/cnpj-pendentes.csv e coleta/cnpj-pendentes-resumo.md. Só consulta: não muda a planilha.

Confiança:
  alta  = um único CNPJ ativo no mesmo endereço (rua e número) e o nome bate com a razão social ou o nome fantasia.
  media = há CNPJ no endereço, mas o nome não bate ou há mais de um que bate (shopping, galeria, filial).
"""
import csv
import gzip
import re
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from buscar_receita import TMP, baixar, ler_zip_csv, pasta_recente, SITUACAO, fmt_cnpj  # noqa: E402
from buscar_cidade import buscar_iat_por_cnpj, IAT_DIAG, data_iat  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CIDADES = ["Londrina", "Maringá", "Apucarana", "Arapongas", "Rolândia", "Cambé", "Cambira", "Ibiporã",
           "Mandaguari", "Jandaia do Sul", "Marialva", "Sarandi"]
PULAR_TIPOS = {"PEV público", "Programa logística reversa"}
# tipos que importam mais (licença): vêm primeiro no resumo
PRIORIDADE = {"Tratamento/destinação final", "Cooperativa/associação", "Coleta e transporte"}

TIPOS_RUA = r"\b(rua|r|avenida|av|rodovia|rod|estrada|est|travessa|tv|alameda|al|praca|pc|via|largo|br|pr)\b"
PARADAS = set(("de da do dos das e em a o ltda me epp eireli sa s cia comercio comercial servicos servico "
               "industria loja filial unidade centro matriz ponto pev mei").split())


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s)


def tokens(s):
    return {t for t in norm(s).split() if len(t) > 2 and t not in PARADAS and not t.isdigit()}


def rua_numero(end):
    """'Rua Carlos Sawade, 408, Centro' -> ('carlos sawade', '408')."""
    s = norm(end)
    m = re.search(r"^(.*?)(?:\s|,)(\d{1,5})(?:\s|$)", s)
    if not m:
        return None, None
    rua = re.sub(TIPOS_RUA, " ", m.group(1))
    rua = re.sub(r"\s+", " ", rua).strip()
    return (rua or None), m.group(2).lstrip("0") or "0"


def mesma_rua(a, b):
    if not a or not b:
        return False
    if a == b:
        return True
    ta, tb = set(a.split()), set(b.split())
    # nomes de rua abreviados: "pres getulio vargas" x "presidente getulio vargas"
    fortes_a = {t for t in ta if len(t) > 3}
    fortes_b = {t for t in tb if len(t) > 3}
    if not fortes_a or not fortes_b:
        return False
    comum = fortes_a & fortes_b
    return len(comum) >= max(1, min(len(fortes_a), len(fortes_b)) - 1)


# ── 1. Receita: todas as empresas das cidades do Desvia ─────────────────
def codigos(url):
    arq = baixar(url + "Municipios.zip", TMP / "Municipios.zip")
    alvo = {norm(c).strip(): c for c in CIDADES}
    return {l[0]: alvo[norm(l[1]).strip()] for l in ler_zip_csv(arq) if len(l) >= 2 and norm(l[1]).strip() in alvo}


def filtrar(url, i, mun):
    for tentativa in range(6):
        if tentativa:
            time.sleep(120 * tentativa)  # o servidor da Receita fica instável por alguns minutos
        try:
            arq = baixar(f"{url}Estabelecimentos{i}.zip", TMP / f"Estabelecimentos{i}.zip")
        except Exception as e:  # noqa: BLE001
            print(f"  Estabelecimentos{i}: download falhou ({e}), tentando de novo ({tentativa + 1})", file=sys.stderr)
            continue
        try:
            out = []
            for l in ler_zip_csv(arq):
                if len(l) < 21 or l[19] != "PR" or l[20] not in mun:
                    continue
                rua = re.sub(TIPOS_RUA, " ", norm(f"{l[13]} {l[14]}"))
                out.append({"cnpj": l[0] + l[1] + l[2], "basico": l[0], "fantasia": l[4].strip(),
                            "situacao": SITUACAO.get(l[5], l[5]), "principal": l[11],
                            "rua": re.sub(r"\s+", " ", rua).strip(), "numero": (l[15] or "").strip().lstrip("0") or "0",
                            "endereco": f"{l[13]} {l[14]}, {l[15]}, {l[17]}".strip(), "municipio": mun[l[20]]})
            arq.unlink(missing_ok=True)
            print(f"  Estabelecimentos{i}: {len(out)}", file=sys.stderr)
            return out
        except Exception as e:  # noqa: BLE001  zip cortado no meio
            print(f"  Estabelecimentos{i}: erro {e}, baixando de novo ({tentativa + 1})", file=sys.stderr)
            arq.unlink(missing_ok=True)
    raise RuntimeError(f"Estabelecimentos{i} falhou 6 vezes")


def razoes(url, basicos):
    """Razão social e natureza jurídica dos CNPJs básicos pedidos (arquivos Empresas0..9)."""
    res = {}

    def um(i):
        for tentativa in range(5):  # o servidor da Receita às vezes corta o download no meio
            arq = baixar(f"{url}Empresas{i}.zip", TMP / f"Empresas{i}.zip")
            try:
                d = {l[0]: (l[1].strip(), l[2]) for l in ler_zip_csv(arq) if len(l) > 2 and l[0] in basicos}
                arq.unlink(missing_ok=True)
                print(f"  Empresas{i}: {len(d)}", file=sys.stderr)
                return d
            except Exception as e:  # noqa: BLE001
                print(f"  Empresas{i}: erro {e}, baixando de novo ({tentativa + 1})", file=sys.stderr)
                arq.unlink(missing_ok=True)
                time.sleep(30 * (tentativa + 1))
        print(f"  Empresas{i}: desisti; razão social fica em branco para esse lote", file=sys.stderr)
        return {}

    with ThreadPoolExecutor(max_workers=3) as ex:
        for f in as_completed([ex.submit(um, i) for i in range(10)]):
            res.update(f.result())
    return res


# ── 2. Cruzamento com a base ─────────────────────────────────────────────
def main():
    TMP.mkdir(parents=True, exist_ok=True)
    url, mes = pasta_recente()
    print(f"Dados abertos do CNPJ: {mes}", file=sys.stderr)
    mun = codigos(url)
    estab = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for f in as_completed([ex.submit(filtrar, url, i, mun) for i in range(10)]):
            estab += f.result()
    print(f"Empresas nas {len(CIDADES)} cidades: {len(estab)}", file=sys.stderr)
    por_end = {}
    for e in estab:
        por_end.setdefault((e["municipio"], e["numero"]), []).append(e)

    pontos = [r for r in csv.DictReader(open(RAIZ / "dados" / "pontos.csv", encoding="utf-8"))
              if not (r.get("CNPJ") or "").strip() and r.get("Tipo de ponto") not in PULAR_TIPOS
              and r.get("Município sede") in CIDADES]
    cand = {}
    for p in pontos:
        rua, num = rua_numero(p.get("Endereço", ""))
        if not num:
            continue
        lst = [e for e in por_end.get((p["Município sede"], num), []) if mesma_rua(rua, e["rua"])]
        if lst:
            cand[p["ID"]] = lst
    basicos = {e["basico"] for lst in cand.values() for e in lst}
    rz = razoes(url, basicos)

    linhas = []
    for p in pontos:
        lst = cand.get(p["ID"], [])
        tp = tokens(p["Nome"])
        bate = []
        for e in lst:
            razao, nat = rz.get(e["basico"], ("", ""))
            e["razao"], e["natureza"] = razao, nat
            if tp & (tokens(razao) | tokens(e["fantasia"])):
                bate.append(e)
        ativas = [e for e in bate if e["situacao"] == "Ativa"]
        if len(ativas) == 1:
            esc, conf, motivo = ativas[0], "alta", "nome e endereço batem; único CNPJ ativo"
        elif len(ativas) > 1:
            esc, conf, motivo = ativas[0], "media", f"{len(ativas)} CNPJs ativos no endereço com nome parecido"
        elif bate:
            esc, conf, motivo = bate[0], "media", f"nome e endereço batem, mas a situação é {bate[0]['situacao']}"
        elif lst:
            ativos = [e for e in lst if e["situacao"] == "Ativa"]
            if not ativos:
                continue
            esc, conf, motivo = ativos[0], "media", f"{len(ativos)} CNPJ(s) ativos no endereço, nome não bate"
        else:
            continue
        linhas.append({"ID": p["ID"], "Nome na base": p["Nome"], "Tipo": p["Tipo de ponto"], "Município": p["Município sede"],
                       "Endereço na base": p["Endereço"], "CNPJ": fmt_cnpj(esc["cnpj"]), "Razão social": esc.get("razao", ""),
                       "Nome fantasia": esc["fantasia"], "Situação": esc["situacao"], "CNAE principal": esc["principal"],
                       "Endereço na Receita": esc["endereco"].title(),
                       "Empresário individual": "sim" if esc.get("natureza") in ("2135", "2305") else "",
                       "Confiança": conf, "Motivo": motivo,
                       "Outros no endereço": "; ".join(f"{fmt_cnpj(e['cnpj'])} {e.get('razao') or e['fantasia']}"
                                                       for e in lst if e is not esc)[:500],
                       "IAT tipo": "", "IAT nº": "", "IAT validade": "", "IAT atividade": ""})

    # ── 3. Licença no IAT pelos CNPJs achados com confiança alta ─────────
    altas = {re.sub(r"\D", "", l["CNPJ"]): l for l in linhas if l["Confiança"] == "alta"}
    # O IAT não devolve o campo cpf_cnpj na resposta: consultar um CNPJ por vez para saber de quem é cada licença.
    erros = 0
    for c, linha in altas.items():
        try:
            _, grupos = buscar_iat_por_cnpj([c])
        except Exception:  # noqa: BLE001
            erros += 1
            continue
        g = next(iter((grupos or {}).values()), None) or {}
        lic = g.get("lic") or {}
        if lic:
            linha.update({"IAT tipo": lic.get("sigla_modalidade") or "", "IAT nº": str(lic.get("num_documento") or ""),
                          "IAT validade": data_iat(lic.get("dt_validade")),
                          "IAT atividade": "; ".join(sorted(a for a in g.get("atividades", []) if a))[:150]})
    if erros:
        IAT_DIAG.append(f"IAT por CNPJ: {erros} consultas com erro")

    campos = list(linhas[0].keys()) if linhas else ["ID"]
    ordem = sorted(linhas, key=lambda l: (l["Confiança"] != "alta", l["Tipo"] not in PRIORIDADE, l["Município"], l["ID"]))
    with open(RAIZ / "coleta" / "cnpj-pendentes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(ordem)

    alta = sum(1 for l in linhas if l["Confiança"] == "alta")
    media = len(linhas) - alta
    com_lic = sum(1 for l in linhas if l["IAT nº"])
    res = [f"# CNPJ dos pontos sem CNPJ ({mes})", "",
           f"- Pontos sem CNPJ procurados (sem PEV público): {len(pontos)}",
           f"- CNPJ achado com confiança alta: {alta}",
           f"- Candidato a conferir (confiança média): {media}",
           f"- Sem nenhum CNPJ no endereço: {len(pontos) - len(linhas)}",
           f"- Licença do IAT achada pelo CNPJ (confiança alta): {com_lic}", ""]
    res += [f"- {d}" for d in IAT_DIAG]
    res += ["", "## Por tipo de ponto", "", "| Tipo | Procurados | Alta | Média |", "| --- | --- | --- | --- |"]
    for t in sorted({p["Tipo de ponto"] for p in pontos}):
        n = sum(1 for p in pontos if p["Tipo de ponto"] == t)
        a = sum(1 for l in linhas if l["Tipo"] == t and l["Confiança"] == "alta")
        m = sum(1 for l in linhas if l["Tipo"] == t and l["Confiança"] == "media")
        res.append(f"| {t} | {n} | {a} | {m} |")
    (RAIZ / "coleta" / "cnpj-pendentes-resumo.md").write_text("\n".join(res) + "\n", encoding="utf-8")
    print("\n".join(res))


if __name__ == "__main__":
    main()
