#!/usr/bin/env python3
"""Lista as empresas ativas de um CNAE principal nas cidades pedidas (dados abertos da Receita),
com a licença achada pelo CNPJ no IAT.

Uso: python3 coleta/receita_por_cnae.py 4771 "Rolândia,Cambé,Londrina"
Saída: coleta/receita-cnae-<cnae>.csv
Serve para achar o CNPJ (e a licença) de pontos que não bateram na busca por endereço,
como farmácias com endereço diferente na Receita.
"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cnpj_pendentes as cp  # noqa: E402
from buscar_receita import TMP, pasta_recente, fmt_cnpj  # noqa: E402
from buscar_cidade import buscar_iat_por_cnpj, data_iat  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


def main():
    cnae = sys.argv[1] if len(sys.argv) > 1 else "4771"
    cidades = [c.strip() for c in (sys.argv[2] if len(sys.argv) > 2 else "Rolândia,Cambé,Londrina").split(",") if c.strip()]
    cp.CIDADES = cidades
    TMP.mkdir(parents=True, exist_ok=True)
    url, mes = pasta_recente()
    print(f"Dados abertos do CNPJ: {mes}; CNAE {cnae}; {cidades}", file=sys.stderr)
    mun = cp.codigos(url)
    estab = []
    for i in range(10):
        estab += [e for e in cp.filtrar(url, i, mun) if e["situacao"] == "Ativa" and e["principal"].startswith(tuple(cnae.split("+")))]
    rz = cp.razoes(url, {e["basico"] for e in estab})

    def lic(c):
        try:
            _, g = buscar_iat_por_cnpj([c])
        except Exception:  # noqa: BLE001
            return c, {}
        g = next(iter((g or {}).values()), None) or {}
        return c, g.get("lic") or {}

    with ThreadPoolExecutor(8) as ex:
        licencas = dict(ex.map(lic, [e["cnpj"] for e in estab]))
    campos = ["Município", "CNPJ", "Razão social", "Nome fantasia", "Endereço na Receita", "CNAE principal",
              "Natureza jurídica", "IAT tipo", "IAT nº", "IAT validade"]
    linhas = []
    for e in sorted(estab, key=lambda e: (e["municipio"], e["fantasia"] or rz.get(e["basico"], ("",))[0])):
        l = licencas.get(e["cnpj"]) or {}
        linhas.append({"Município": e["municipio"], "CNPJ": fmt_cnpj(e["cnpj"]),
                       "Razão social": rz.get(e["basico"], ("", ""))[0], "Nome fantasia": e["fantasia"],
                       "Endereço na Receita": e["endereco"].title(), "CNAE principal": e["principal"], "Natureza jurídica": rz.get(e["basico"], ("", ""))[1],
                       "IAT tipo": l.get("sigla_modalidade") or "", "IAT nº": str(l.get("num_documento") or ""),
                       "IAT validade": data_iat(l.get("dt_validade")) if l else ""})
    saida = RAIZ / "coleta" / f"receita-cnae-{cnae}.csv"
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} empresas ativas; {sum(1 for l in linhas if l['IAT nº'])} com licença no IAT -> {saida}")


if __name__ == "__main__":
    main()
