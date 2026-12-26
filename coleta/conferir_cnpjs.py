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
vistas = []  # todos os registros do IAT, inclusive os que o agrupamento descarta
agrupar = bc.agrupar
bc.agrupar = lambda todos, so_residuos=True: vistas.extend(todos) or agrupar(todos, so_residuos)
_, iat = bc.buscar_iat_por_cnpj(cnpjs)
iat = {c.zfill(14): e for c, e in iat.items()}  # o IAT guarda o CNPJ como número, sem os zeros do começo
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
for a in vistas:
    print(a.get("cpf_cnpj"), a.get("sigla_modalidade"), a.get("num_documento"), bc.data_iat(a.get("dt_validade")),
          a.get("desc_grupo_atividade"), a.get("desc_atividade"), a.get("nome_municipio"), sep=" | ")
print("\n".join(bc.IAT_DIAG))  # diz quantos CNPJs deram erro no IAT
