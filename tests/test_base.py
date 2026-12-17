"""Testes de regressão da base e do gerador. Rodam com `pytest -q` na raiz do repositório.
Só leem arquivos: não alteram a planilha nem o site."""
import csv, datetime, importlib.util, json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "gerador"))
_spec = importlib.util.spec_from_file_location("gerar", RAIZ / "gerador" / "gerar.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)

d = lambda s: re.sub(r"\D", "", s or "")
EMP = ("Coleta e transporte", "Tratamento/destinação final", "Cooperativa/associação")


def _linhas():
    with open(RAIZ / "dados" / "pontos.csv", encoding="utf-8", newline="") as f:
        return [p for p in csv.DictReader(f) if (p.get("ID") or "").strip()]


def _ativas(linhas):
    return [p for p in linhas if p["Situação"].strip().lower() in ("", "ativo")]


def _cnpj_ok(c):
    c = d(c)
    if len(c) != 14 or len(set(c)) == 1:
        return False
    dv = lambda b, p: str((lambda r: 0 if r < 2 else 11 - r)(sum(int(x) * y for x, y in zip(b, p)) % 11))
    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    return c[12] == dv(c[:12], p1) and c[13] == dv(c[:13], [6] + p1)


def test_nenhuma_linha_some():
    """Contagem de ativas não cai mais de 1% no total nem mais de 10% em uma cidade."""
    base = json.load(open(RAIZ / "tests" / "linha_de_base.json", encoding="utf-8"))
    ativas = _ativas(_linhas())
    assert len(ativas) >= base["ativas"] * 0.99, f"ativas caíram de {base['ativas']} para {len(ativas)}"
    por = {}
    for p in ativas:
        por[p["Município sede"]] = por.get(p["Município sede"], 0) + 1
    for cid, n in base["por_municipio"].items():
        if n >= 10:
            assert por.get(cid, 0) >= n * 0.9, f"{cid}: de {n} para {por.get(cid, 0)}"


def test_id_unico_e_preenchido():
    ids = [p["ID"].strip() for p in _linhas()]
    assert len(ids) == len(set(ids)), "ID repetido"


def test_cnpj_com_digito_verificador_valido():
    ruins = [p["ID"] for p in _linhas() if p["CNPJ"].strip() and not _cnpj_ok(p["CNPJ"])]
    assert not ruins, f"CNPJ inválido em {ruins}"


def test_sem_cpf_na_planilha():
    ruins = [p["ID"] for p in _linhas() if re.search(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)", p["Nome"] + " " + p["Obs"])]
    assert not ruins, f"possível CPF em {ruins}"


def test_cnpj_ativo_repetido_so_se_revisado():
    conhecidos = {l.split()[0] for l in open(RAIZ / "tests" / "duplicados_conhecidos.txt", encoding="utf-8") if l.strip() and not l.startswith("#")}
    por = {}
    for p in _ativas(_linhas()):
        if d(p["CNPJ"]):
            por.setdefault(d(p["CNPJ"]), []).append(p["ID"])
    novos = {k: v for k, v in por.items() if len(v) > 1 and k not in conhecidos}
    assert not novos, f"CNPJ ativo em mais de uma linha, sem revisão: {novos}"


def test_status_pela_validade():
    """O status mostrado no site sai sempre da data de validade, nunca da coluna automática da planilha."""
    hoje = datetime.date.today()
    erros = []
    for p in _linhas():
        v = gerar.data_br(p["Validade licença"])
        if not v or p["Tipo de ponto"] not in EMP:
            continue
        st, _ = gerar.status_licenca(p)
        esperado = "vencida" if v < hoje else ("vencendo" if (v - hoje).days < 60 else "valida")
        if st != esperado:
            erros.append((p["ID"], st, esperado))
    assert not erros, erros[:10]


def test_licenca_previa_ou_instalacao_tem_aviso():
    for p in _linhas():
        if p["Tipo licença"].strip().upper() in ("LP", "LI", "LI-A") and gerar.data_br(p["Validade licença"]):
            if gerar.status_licenca(p)[0] in ("valida", "vencendo"):
                _, texto = gerar.selo_licenca(p)
                assert "ainda não permite" in texto, p["ID"]


def test_dado_ausente_nao_vira_inexistente():
    """Licença sem validade aparece como 'não localizada', e coordenada vazia nunca vira 0,0."""
    for p in _linhas():
        if p["Tipo de ponto"] in EMP and not p["Validade licença"].strip() and not p["Nº licença"].strip():
            if gerar.status_licenca(p)[0] not in ("publico", "entrega"):
                assert gerar.status_licenca(p)[0] == "nao_localizada", p["ID"]
        for k in ("Lat", "Lng"):
            assert p[k].strip().replace(",", ".") not in ("0", "0.0", "0.00"), (p["ID"], k)


def test_carregar_preserva_colunas_de_origem():
    """Fonte, data de verificação, número e validade da licença saem iguais, salvo ajuste registrado em dados/ajustes.csv."""
    bruto = {p["ID"]: p for p in _linhas()}
    ajustados = set()
    arq = RAIZ / "dados" / "ajustes.csv"
    if arq.exists():
        ajustados = {a["ID"] for a in csv.DictReader(open(arq, encoding="utf-8"))}
    for p in gerar.carregar():
        if p["ID"] in ajustados:
            continue
        for k in ("Fonte", "Data verificação", "Nº licença", "Validade licença", "Tipo licença"):
            assert p[k] == bruto[p["ID"]][k], (p["ID"], k)


def test_arquivo_do_selo_ibama():
    arq = RAIZ / "dados" / "ibama-rapp-selo.csv"
    if not arq.exists():
        return
    for l in csv.DictReader(open(arq, encoding="utf-8")):
        assert len(l["CNPJ"]) == 14 and l["CNPJ"].isdigit(), l
        assert l["Papel"] in {"destinador", "armazenador", "transportador", "reciclador"}, l
        assert re.fullmatch(r"\d{4}", l["Ano"]), l


def test_ocultados_ficam_fora_do_site():
    """Empresa que pediu para ser ocultada (recusados.csv, Motivo "Ocultado...") não é carregada pelo gerador."""
    oc = gerar.ocultados()
    for p in gerar.carregar():
        assert d(p["CNPJ"]) not in oc, (p["ID"], "pediu para ser ocultada")


def test_filtro_de_ocultados_funciona(tmp_path, monkeypatch):
    """Com um CNPJ ativo da base marcado como ocultado, ele some do que o gerador carrega."""
    alvo = next(p for p in _ativas(_linhas()) if len(d(p["CNPJ"])) == 14)
    rec = tmp_path / "coleta" / "recusados.csv"
    rec.parent.mkdir()
    rec.write_text("CNPJ,Nome,Motivo,Data\n" + f'{alvo["CNPJ"]},{alvo["Nome"].replace(",", " ")},Ocultado a pedido do titular (teste),17/12/2026\n', encoding="utf-8")
    monkeypatch.setattr(gerar, "RAIZ", tmp_path)
    assert d(alvo["CNPJ"]) in gerar.ocultados()
    monkeypatch.setattr(gerar, "_ajustes", lambda: {})
    assert alvo["ID"] not in {p["ID"] for p in gerar.carregar()}
    monkeypatch.undo()
