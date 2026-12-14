#!/usr/bin/env python3
"""Auditoria determinística da base (sem IA, só leitura): lê dados/pontos.csv e grava coleta/auditoria-base.md
com indicadores e a lista de anomalias (com IDs, para olhar só esses registros)."""
import csv, re, datetime
from collections import Counter, defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent.parent
HOJE = datetime.date.today()
EMP = ("Coleta e transporte", "Tratamento/destinação final", "Cooperativa/associação")
DISPENSA = {"DLAE", "DLAM", "DILA", "DLAE-A"}
PREVIA = {"LP", "LI", "LI-A"}
d = lambda s: re.sub(r"\D", "", s or "")
data = lambda s: (lambda t: datetime.datetime.strptime(t, "%d/%m/%Y").date())(s.strip()) if re.fullmatch(r"\s*\d{2}/\d{2}/\d{4}\s*", s or "") else None


def cnpj_ok(c):
    c = d(c)
    if len(c) != 14 or len(set(c)) == 1:
        return False
    dv = lambda b, p: str((lambda r: 0 if r < 2 else 11 - r)(sum(int(x) * y for x, y in zip(b, p)) % 11))
    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    return c[12] == dv(c[:12], p1) and c[13] == dv(c[:13], [6] + p1)


def calc(v):
    return "Vencida" if v < HOJE else ("Vencendo" if (v - HOJE).days < 60 else "Válida")


linhas = list(csv.DictReader(open(R / "dados" / "pontos.csv", encoding="utf-8")))
ativas = [p for p in linhas if (p["Situação"].strip().lower() in ("", "ativo"))]
emp = [p for p in linhas if p["Tipo de ponto"] in EMP]
vazio = lambda L, k: sum(1 for p in L if not p[k].strip())
pct = lambda a, b: f"{a} de {b} ({100 * a / b:.0f}%)" if b else "0"

diverge = []
for p in linhas:
    v = data(p["Validade licença"])
    if v and calc(v) != p["Status licença (auto)"]:
        diverge.append((p["ID"], p["Validade licença"], p["Status licença (auto)"], calc(v)))
inval = [p["ID"] for p in linhas if p["CNPJ"].strip() and not cnpj_ok(p["CNPJ"])]
por_cnpj = defaultdict(list)
for p in ativas:
    if d(p["CNPJ"]):
        por_cnpj[d(p["CNPJ"])].append(p)
rep = {k: v for k, v in por_cnpj.items() if len(v) > 1}
vig = [p for p in emp if (v := data(p["Validade licença"])) and v >= HOJE]
disp = [p for p in vig if p["Tipo licença"].strip().upper() in DISPENSA]
previa = [p for p in vig if p["Tipo licença"].strip().upper() in PREVIA]
sem_num = [p["ID"] for p in linhas if p["Validade licença"].strip() and not p["Nº licença"].strip()]
verif = [(HOJE - v).days for p in emp if (v := data(p["Data verificação"]))]
verif.sort()

L = [f"# Auditoria da base ({HOJE:%d/%m/%Y})", "", "Gerado por `coleta/auditar.py`. Só leitura; não usa IA nem altera dados.", "",
     "## Indicadores", "",
     f"- Linhas: {len(linhas)} (ativas: {len(ativas)}); empresas: {len(emp)}",
     f"- CNPJ preenchido: {pct(sum(1 for p in linhas if p['CNPJ'].strip()), len(linhas))}; empresas: {pct(len(emp) - vazio(emp, 'CNPJ'), len(emp))}",
     f"- CNPJ com dígito verificador inválido: {len(inval)}",
     f"- Fonte vazia: {vazio(linhas, 'Fonte')}; data de verificação vazia: {vazio(linhas, 'Data verificação')}",
     f"- Mediana da idade da verificação (empresas): {verif[len(verif) // 2] if verif else 'n/d'} dias; acima de 90 dias: {sum(1 for x in verif if x > 90)}",
     f"- Empresas com validade de licença: {pct(len(emp) - vazio(emp, 'Validade licença'), len(emp))}",
     f"- Empresas com validade futura: {len(vig)}; delas, dispensas (DLAE, DLAM, DILA): {pct(len(disp), len(vig))}; licença prévia ou de instalação: {len(previa)}",
     f"- Classe NBR 10004 preenchida (empresas): {pct(len(emp) - vazio(emp, 'Classe NBR 10004'), len(emp))}",
     f"- Coordenada (empresas): {pct(len(emp) - vazio(emp, 'Lat'), len(emp))}; telefone: {pct(len(emp) - vazio(emp, 'Telefone'), len(emp))}",
     f"- Status da planilha diverge da validade: {len(diverge)}",
     f"- Validade sem número da licença: {len(sem_num)}",
     f"- CNPJ ativo em mais de uma linha: {len(rep)} CNPJs", ""]
L += ["## Anomalias (IDs para consulta pontual)", "",
      "### Dispensas exibidas com nome de licença (ajuste de redação)", ""] + [f"- {p['ID']} {p['Nome'][:50]} ({p['Tipo licença']} até {p['Validade licença']})" for p in disp[:200]]
L += ["", "### Licença prévia ou de instalação com validade futura", ""] + [f"- {p['ID']} {p['Nome'][:50]} ({p['Tipo licença']})" for p in previa] + ["", "### Status da planilha diferente da validade", ""]
L += [f"- {i}: validade {v}, planilha \"{a}\", calculado \"{c}\"" for i, v, a, c in diverge]
L += ["", "### CNPJ ativo em mais de uma linha", ""] + [f"- {k}: " + "; ".join(f"{x['ID']} {x['Nome'][:30]}" for x in v) for k, v in rep.items()]
L += ["", "### CNPJ inválido", ""] + [f"- {i}" for i in inval] + ["", "### Validade sem número", ""] + [f"- {i}" for i in sem_num]
(R / "coleta" / "auditoria-base.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[:22]))
