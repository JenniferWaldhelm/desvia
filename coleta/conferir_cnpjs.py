#!/usr/bin/env python3
"""Confere uma lista de CNPJs antes de incluir pontos na base: situação, nome fantasia e endereço
na Receita e licença no IAT (pelo CNPJ).

Uso: python3 coleta/conferir_cnpjs.py coleta/conferir-cnpjs.txt   (um CNPJ por linha)
Grava coleta/conferir-cnpjs.csv. Não altera o site nem a planilha."""
import csv
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buscar_cidade as bc  # noqa: E402

cnpjs = [bc.so_digitos(l) for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if bc.so_digitos(l)]
# Um CNPJ por consulta: o IAT às vezes devolve o campo do CNPJ vazio, e num lote não daria
# para saber de quem é cada licença.
iat, vistas = {}, []
for c in cnpjs:
    _, grupos = bc.buscar_iat_por_cnpj([c])
    lics = [e["lic"] for e in grupos.values() if e["lic"]]
    vistas += [(c, l) for l in lics]
    if lics:
        iat[c] = {"lic": max(lics, key=lambda l: l.get("dt_validade") or 0)}
with open(Path(__file__).resolve().parent / "conferir-cnpjs.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["CNPJ", "Situação", "Nome fantasia", "Endereço na Receita", "Telefone", "Empresário individual",
                "IAT tipo", "IAT nº", "IAT validade"])
    for c in cnpjs:
        r = bc.receita(c)
        lic = (iat.get(c) or {}).get("lic") or {}
        w.writerow([bc.fmt_cnpj(c), r["situacao"], r["fantasia"], r["endereco"], r["telefone"], "sim" if r["pf"] else "",
                    lic.get("sigla_modalidade") or "", lic.get("num_documento") or "", bc.data_iat(lic.get("dt_validade"))])
        time.sleep(1)
for c, a in vistas:
    print(bc.fmt_cnpj(c), {k: v for k, v in a.items() if v not in (None, "")}, sep=" | ")
print(f"CNPJ com erro no IAT: {sum('com erro' in d for d in bc.IAT_DIAG)} de {len(cnpjs)}")
