"""Diagnóstico da API do GoatCounter (roda na ação Buscas da semana se DIAG=1)."""
import json, os, urllib.parse, urllib.request
SITE = "https://projetodesvia.goatcounter.com"
TOKEN = os.environ["GOATCOUNTER_TOKEN"]
def t(caminho, **p):
    url = f"{SITE}/api/v0/{caminho}?" + urllib.parse.urlencode(p, doseq=True)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r); print("OK ", caminho, p, str(d)[:200])
    except Exception as e:
        print("ERR", caminho, p, type(e).__name__, str(getattr(e, "read", lambda: b"")()[:150] if hasattr(e, "read") else e)[:150])
t("stats/hits", limit=5)
t("stats/hits", start="2026-12-09T00:00:00Z", end="2026-12-15T23:59:59Z", limit=5)
t("stats/hits", start="2026-12-15T00:00:00Z", end="2026-12-15T23:59:59Z", limit=5)
t("stats/hits", start="2026-11-16T00:00:00Z", end="2026-11-22T23:59:59Z", limit=5)
t("stats/hits", start="2026-12-09T00:00:00Z", end="2026-12-15T23:59:59Z", limit=5, path_by_name="true")
t("stats/toprefs", start="2026-12-09T00:00:00Z", end="2026-12-15T23:59:59Z", limit=5)
t("stats/browsers", start="2026-12-09T00:00:00Z", end="2026-12-15T23:59:59Z", limit=5)
