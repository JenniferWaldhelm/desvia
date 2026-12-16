"""Baixa mapas do Google My Maps (KML) e grava um GeoJSON bruto com pasta, nome e descrição de cada polígono.
Uso: python coleta/mymaps_baixar.py <cidade> <mid> [<mid> ...]
Saída: coleta/mymaps/<cidade>-<mid>.geojson (revisar antes de virar dados/setores-<cidade>.geojson)."""
import sys, json, urllib.request, xml.etree.ElementTree as ET, pathlib

NS = {"k": "http://www.opengis.net/kml/2.2"}


def anel(txt):
    pts = []
    for t in txt.split():
        p = t.split(",")
        pts.append([round(float(p[0]), 5), round(float(p[1]), 5)])
    return pts


def poligonos(pm):
    out = []
    for pg in pm.iter("{%s}Polygon" % NS["k"]):
        rings = []
        ob = pg.find(".//k:outerBoundaryIs//k:coordinates", NS)
        if ob is None:
            continue
        rings.append(anel(ob.text))
        for ib in pg.findall(".//k:innerBoundaryIs//k:coordinates", NS):
            rings.append(anel(ib.text))
        out.append(rings)
    return out


def main():
    cidade, mids = sys.argv[1], sys.argv[2:]
    pasta = pathlib.Path("coleta/mymaps"); pasta.mkdir(parents=True, exist_ok=True)
    for mid in mids:
        url = f"https://www.google.com/maps/d/kml?mid={mid}&forcekml=1"
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        root = ET.fromstring(raw)
        doc = root.find("k:Document", NS)
        titulo = (doc.findtext("k:name", "", NS) or "").strip()
        feats = []

        def andar(no, pasta_nome):
            for ch in no:
                tag = ch.tag.split("}")[1]
                if tag == "Folder":
                    andar(ch, (ch.findtext("k:name", "", NS) or "").strip())
                elif tag == "Placemark":
                    polys = poligonos(ch)
                    if not polys:
                        continue
                    geom = {"type": "Polygon", "coordinates": polys[0]} if len(polys) == 1 else {"type": "MultiPolygon", "coordinates": polys}
                    desc = (ch.findtext("k:description", "", NS) or "").strip()
                    dados = {d.get("name"): (d.findtext("k:value", "", NS) or "").strip() for d in ch.findall(".//k:Data", NS)}
                    feats.append({"type": "Feature", "geometry": geom,
                                  "properties": {"pasta": pasta_nome, "nome": (ch.findtext("k:name", "", NS) or "").strip(),
                                                 "descricao": desc[:500], **{k: v[:200] for k, v in dados.items() if k}}})
        andar(doc, "")
        arq = pasta / f"{cidade}-{mid}.geojson"
        json.dump({"type": "FeatureCollection", "titulo": titulo, "mid": mid, "features": feats}, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{arq}: '{titulo}', {len(feats)} polígonos")


if __name__ == "__main__":
    main()
