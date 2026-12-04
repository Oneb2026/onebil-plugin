---
name: dre-visual
description: Apresenta o DRE do ERP como um PAINEL VISUAL (cartões de resumo, gráfico de cascata da receita ao resultado, comparativo mês a mês e tabela com barras de percentual), em vez de uma tabela simples. Use quando o usuário pedir "DRE", "resultado do mês", "mostre o DRE", "DRE de agosto", "painel do DRE", "dashboard do resultado", ou comparar meses e lojas no DRE. Os números vêm sempre da tool `dre` do OndB.
---

# DRE visual

Esta skill só muda a **apresentação**. Os números vêm da tool `dre` do OndB, com as somas feitas no servidor.
Nunca refaça contas por conta própria e nunca invente valor.

<!--
  MODELO GENÉRICO (serve para qualquer cliente). A forma do painel está em modelo-painel.html, nesta mesma pasta.
  Nenhum nome de linha é fixo aqui: as linhas e a ordem vêm da própria tool `dre` de cada cliente.
-->

## 1. Buscar os dados

1. Chame a tool `dre` com o período pedido (padrão da tool = mês passado):
   - um mês: `mes_inicio` e `mes_fim` iguais (ex.: `2026-08`);
   - comparar meses: `colunas = MES`;
   - por loja: `colunas = EMPRESA`, ou `empresa = <nome ou código>` para uma loja só.
2. **Leia os `avisos`.** Se disserem que a contabilidade do mês "parece NÃO estar fechada", repasse o texto em
   `avisos` do painel e diga isso ao usuário, oferecendo o último mês fechado.
3. Use os valores **exatamente como vieram** (receitas positivas, custos e despesas negativos): sem arredondar, sem
   inverter sinal, sem recalcular.

## 2. Montar o painel

1. Leia o arquivo `modelo-painel.html` (nesta pasta da skill) e use-o como página HTML (artefato).
2. Troque **somente** o bloco entre `/* ===== DADOS` e `/* ===== FIM DOS DADOS ===== */`. O resto (estilo,
   gráficos, formatação em reais) não muda.
3. Preencha o bloco `DATA`:
   - `titulo`, `empresa` ("Consolidado" ou o nome da loja), `avisos` (lista de textos, pode ser vazia).
   - `linhas`: **todas** as linhas do `dre`, na ordem, com `descricao`, `tipo`, `valor` e `percentual` copiados
     da resposta.
   - `kpis`: 4 cartões, com `valor` e `pct` copiados da linha correspondente: a primeira linha (receita bruta), a
     receita líquida, o resultado operacional/bruto e o resultado líquido (a última linha, com `destaque:true`).
     Escolha pela `descricao` das linhas do cliente.
   - `cascata`: usa as linhas de subtotal (`tipo = RESULTADO`) do primeiro nível. Cada subtotal entra com
     `total:true`. Entre dois subtotais entram, como variação (sem `total`), as linhas que levam de um ao outro.
     A primeira é a receita bruta. A última é o resultado líquido.
     Use o campo `dependeDe` de cada linha de subtotal (ordem + sinal das linhas de que ele depende) para saber
     quais variações entram: um subtotal é a soma das linhas de que depende.
     O painel confere a cascata sozinho. Se aparecer "Cascata não fecha", revise as variações escolhidas.
   - `meses`: só quando `colunas = MES`: `{rotulos:["jun/26",...], receita:[...], resultado:[...]}`, com os valores
     de `valores` da receita bruta e do resultado líquido de cada mês. Sem comparativo, `null`.
4. Mostre o resultado como artefato. Depois dele, no máximo 3 observações curtas: o que mais pesa, o que mais
   variou (se houver mais de um mês) e a margem final.

## 3. Conferência

- O resultado líquido do painel é o da última linha do `dre`. Se houver `ajustes`, informe a diferença para o
  resultado oficial do ERP (`reconciliacao`).
- Nunca apresente como definitivo um mês com aviso de contabilidade aberta.

## 4. Depois do painel

Se o usuário quiser **simular valores, projetar ou montar orçamento**, ofereça gerar a planilha de simulação do DRE
(skill `dre-planilha`), que fica no Drive/OneDrive dele.
