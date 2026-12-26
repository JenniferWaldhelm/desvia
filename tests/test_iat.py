"""Busca de licença no IAT: o servidor pode devolver o CNPJ vazio, e cada licença tem de ir para a empresa certa."""
import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "coleta"))
import buscar_cidade as bc  # noqa: E402


def test_licenca_vai_para_a_empresa_certa_sem_cnpj_na_resposta(monkeypatch):
    base = {1234567000195: [(1, 100), (2, 200)], 79430682008530: [(3, 300)]}

    def falso(url, **_):
        onde = urllib.parse.parse_qs(url.split("?")[1])["where"][0]
        pedidos = [int(c) for c in re.search(r"\((.*)\)", onde).group(1).split(",")]
        return json.dumps({"features": [
            {"attributes": {"cpf_cnpj": None, "nome_razao_social": "X", "num_documento": n, "dt_validade": v}}
            for c in pedidos for n, v in base.get(c, [])]})

    monkeypatch.setattr(bc, "get", falso)
    outros = [str(c) for c in range(10 ** 13, 10 ** 13 + 90)]
    _, achadas = bc.buscar_iat_por_cnpj([str(c).zfill(14) for c in base] + outros)
    assert {c: e["lic"]["num_documento"] for c, e in achadas.items()} == {"01234567000195": 2, "79430682008530": 3}
