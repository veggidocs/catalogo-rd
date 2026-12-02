# Catálogo RD Station (Veggi)

Converte o feed do Google Shopping da Uoou no XML de catálogo que o RD Station pede.

- **Link para cadastrar no RD:** https://veggidocs.github.io/catalogo-rd/rd-catalogo.xml
- **Atualiza sozinho** uma vez por dia, às 6h15 de Brasília (GitHub Actions). Para atualizar na hora, abra o repositório no GitHub,
  vá em **Actions → Atualizar catálogo RD → Run workflow**.
- **Fonte:** https://www.useveggi.com.br/external/d41d8cd98f0/google-shopping-products-feed.xml
  (se a Uoou trocar esse link, troque a linha `FEED =` no `converter.py`).

## Como os campos são preenchidos

| RD | Vem do feed do Google |
|---|---|
| Produto `id` | `item_group_id` (código pai, ex.: 21.11.0128). É o mesmo ID que o RD Tracker da loja envia. |
| Produto `title` | título sem " - Tamanho X - Cor Y" |
| `categories` | `product_type` ("Novidades > Lançamentos > Feminino" vira "Novidades,Lançamentos,Feminino") |
| Variação `id` e `sku` | `g:id` (ex.: 21.11.0128-P-BRANCO) |
| Variação `title` | "Tamanho: P / Cor: Branco" |
| `price` / `compare_at_price` | com promoção: `price` = preço promocional, `compare_at_price` = preço cheio |
| `inventory_quantity` | 1 se "in stock", 0 se não. O feed da Uoou não informa quantidade. |

Se o feed vier com menos de 100 produtos (feed quebrado), o conversor **não publica**, para não esvaziar o catálogo no RD.

## Rodar no computador

```
cd "c:\Projetos\uoou shop\catalogo-rd"
python converter.py
```
