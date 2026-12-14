"""Cruza dados/pontos.csv com o RAPP/IBAMA (coleta/ibama-rapp-pr.csv) e escreve coleta/ibama-conferencia.md.
Só leitura: não altera a planilha nem o site."""
import csv, re, datetime
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
d = lambda s: re.sub(r"\D", "", s or "")
rapp = defaultdict(lambda: defaultdict(set))
for x in csv.DictReader(open(R / "coleta/ibama-rapp-pr.csv", encoding="utf-8")):
    if x["Papel"] != "gerador":
        rapp[d(x["CNPJ"])][x["Papel"]].add(x["Ano"])
ok, sem_rapp, venc = [], [], []
for p in csv.DictReader(open(R / "dados/pontos.csv", encoding="utf-8")):
    c = d(p["CNPJ"])
    # a coluna "Status licença (auto)" da planilha diverge da validade em algumas linhas; o site recalcula pela validade
    try:
        v = datetime.datetime.strptime(p["Validade licença"].strip(), "%d/%m/%Y").date()
        hoje = datetime.date.today()
        st = "Vencida" if v < hoje else ("Vencendo" if (v - hoje).days < 60 else "Válida")
    except ValueError:
        st = "Não localizada"
    tipo = p["Tipo de ponto"]
    if not c or "tratamento" not in tipo.lower() and "destina" not in tipo.lower() and "coleta" not in p["Serviço"].lower():
        continue
    if c in rapp:
        papeis = "; ".join(f"{k} ({max(v)})" for k, v in sorted(rapp[c].items()))
        ok.append((p["Nome"], p["Município sede"], st, papeis))
        if st not in ("Válida", "valida", "Vencendo", "vencendo"):
            venc.append((p["Nome"], p["Município sede"], st, papeis))
    elif st in ("Válida", "valida"):
        sem_rapp.append((p["Nome"], p["Município sede"], p["Resíduos aceitos"][:70]))
L = ["# Conferência entre IAT/planilha e RAPP/IBAMA", "",
     f"- Empresas de coleta/destinação com CNPJ que aparecem no RAPP: {len(ok)}",
     f"- Aparecem no RAPP mas a licença vencida ou não localizada na planilha (revisar): {len(venc)}",
     f"- Licença válida e nunca aparecem no RAPP (normal para quem só recebe resíduo classe II/RCC): {len(sem_rapp)}", "",
     "## Revisar: aparece no RAPP, licença vencida ou não localizada", ""]
L += [f"- {n} ({m}): {s}; RAPP: {p}" for n, m, s, p in venc] or ["- nenhuma"]
L += ["", "## Confirmadas nas duas fontes", ""] + [f"- {n} ({m}): {p}" for n, m, s, p in sorted(ok)]
with open(R / "dados/ibama-rapp-selo.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["CNPJ", "Papel", "Ano"])
    for c in sorted(rapp):
        if not c:
            continue  # linha sem CNPJ no RAPP não vira selo
        for k, v in sorted(rapp[c].items()):
            w.writerow([c, k, max(v)])
(R / "coleta/ibama-conferencia.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(ok), len(venc), len(sem_rapp))
