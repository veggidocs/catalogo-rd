# -*- coding: utf-8 -*-
"""
Converte o feed do Google Shopping da Uoou no XML de catálogo do RD Station.

Uso:   python converter.py [saida.xml]
Fonte: https://www.useveggi.com.br/external/d41d8cd98f0/google-shopping-products-feed.xml

Formato do RD (modelo enviado pelo RD):
  <Products><Product>id,title,description,link,image_link,categories,status
    <Variants><Variant>id,title,description,link,image_link,price,compare_at_price,sku,inventory_quantity

Regras:
- Produto  = item_group_id do feed (código pai, ex.: 21.11.0128). É o mesmo productId que o
  RD Tracker da loja envia (dataLayer), então visitas/carrinhos casam com o catálogo.
- Variação = g:id do feed (SKU completo, ex.: 21.11.0128-P-BRANCO).
- Preço: com sale_price -> price = sale_price e compare_at_price = price cheio.
- Estoque: o feed da Uoou só diz "in stock"/"out of stock" (não há quantidade). Vai 1 ou 0.
"""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import OrderedDict

FEED = "https://www.useveggi.com.br/external/d41d8cd98f0/google-shopping-products-feed.xml"
G = "{http://base.google.com/ns/1.0}"


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (catalogo-rd Veggi)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def txt(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def valor(preco):
    """'153.90 BRL' -> '153.90'"""
    m = re.search(r"[\d.]+", preco or "")
    return f"{float(m.group()):.2f}" if m else ""


def titulo_produto(t):
    """'Camisola Regata Aberta - Tamanho P - Cor BRANCO' -> 'Camisola Regata Aberta'"""
    return re.sub(r"\s+-\s+(Tamanho|Cor)\b.*$", "", t).strip()


def capitaliza(s):
    return " ".join(w[:1].upper() + w[1:].lower() for w in (s or "").split())


def converter(xml_bytes):
    raiz = ET.fromstring(xml_bytes)
    grupos = OrderedDict()
    for it in raiz.iter("item"):
        pai = txt(it, G + "item_group_id") or txt(it, G + "id")
        grupos.setdefault(pai, []).append(it)

    out = ET.Element("Products")
    n_var = 0
    for pai, itens in grupos.items():
        p0 = itens[0]
        cats = OrderedDict()
        for it in itens:
            for c in txt(it, G + "product_type").split(">"):
                if c.strip():
                    cats[c.strip()] = 1

        prod = ET.SubElement(out, "Product")
        for tag, v in [
            ("id", pai),
            ("title", titulo_produto(txt(p0, "title"))),
            ("description", txt(p0, G + "description")),
            ("link", txt(p0, "link")),
            ("image_link", txt(p0, G + "image_link")),
            ("categories", ",".join(cats)),
            ("status", "published"),
        ]:
            ET.SubElement(prod, tag).text = v

        vs = ET.SubElement(prod, "Variants")
        for it in itens:
            cheio, promo = valor(txt(it, G + "price")), valor(txt(it, G + "sale_price"))
            partes = []
            if txt(it, G + "size"):
                partes.append("Tamanho: " + txt(it, G + "size"))
            if txt(it, G + "color"):
                partes.append("Cor: " + capitaliza(txt(it, G + "color")))
            v = ET.SubElement(vs, "Variant")
            campos = [
                ("id", txt(it, G + "id")),
                ("title", " / ".join(partes) or txt(it, "title")),
                ("description", txt(it, G + "description")),
                ("link", txt(it, "link")),
                ("image_link", txt(it, G + "image_link")),
            ]
            if promo and cheio and float(promo) < float(cheio):
                campos += [("price", promo), ("compare_at_price", cheio)]
            else:
                campos += [("price", cheio)]
            campos += [
                ("sku", txt(it, G + "id")),
                ("inventory_quantity", "1" if txt(it, G + "availability") == "in stock" else "0"),
            ]
            for tag, val in campos:
                ET.SubElement(v, tag).text = val
            n_var += 1

    ET.indent(out, space="  ")
    xml = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(out, encoding="utf-8")
    return xml, len(grupos), n_var


if __name__ == "__main__":
    saida = sys.argv[1] if len(sys.argv) > 1 else "rd-catalogo.xml"
    xml, n_prod, n_var = converter(baixar(FEED))
    if n_prod < 100:  # proteção: feed vazio/quebrado não pode apagar o catálogo do RD
        sys.exit(f"Feed da Uoou veio com só {n_prod} produtos — não vou publicar.")
    with open(saida, "wb") as f:
        f.write(xml)
    print(f"{n_prod} produtos, {n_var} variações -> {saida}")
