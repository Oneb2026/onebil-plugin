---
name: dre-planilha
description: Gera uma PLANILHA do DRE (Excel/Google Sheets) com fórmulas para o usuário SIMULAR valores e montar ORÇAMENTO. Os impostos, o CMV e as demais linhas variáveis acompanham a receita quando o usuário muda a venda, e os totais recalculam sozinhos. Use quando o usuário pedir "DRE em planilha", "DRE no Excel", "simular o DRE", "e se a venda subir", "planilha para simulação", "projeção", "orçamento do DRE", "planilha de orçamento". Os números vêm sempre da tool `dre` do OndB.
---

# DRE em planilha (simulação)

Gera um `.xlsx` com o DRE do ERP e fórmulas, para o usuário simular. **Não improvise a planilha:** use o script
`gerar_planilha.py` desta pasta. Ele monta a estrutura certa, com as regras de cada total vindas do próprio ERP.

<!--
  MODELO GENÉRICO (serve para qualquer cliente). Nada aqui é fixo de um cliente: as linhas, a ordem e as regras dos
  totais (dependeDe) vêm da tool `dre` do cliente. Só a lista da seção 4 pode ser ajustada por cliente.
-->

## 1. Buscar os dados

1. Chame a tool `dre` com `abrir_linhas = ["TODAS"]` e o período pedido (padrão = mês passado). Para uma loja só, use
   `empresa`. Se o usuário usar `ajustes` (excluir/mover contas), passe os mesmos.
2. **Leia os `avisos`.** Se a contabilidade do mês "parece NÃO estar fechada", avise o usuário e ofereça o último mês
   fechado. Não gere a planilha com um mês aberto sem dizer isso.

## 2. Montar a entrada do script

Crie um arquivo `entrada.json` com os valores **copiados da resposta da tool**, sem recalcular nada:

```json
{
  "titulo": "DRE com simulação · Exemplo · Consolidado",
  "linhas": [[1, "RECEITA BRUTA", "R", 1000000.00, "2+"], [2, "VENDA DE MERCADORIAS", "C", 1000000.00, ""]],
  "contas": [["VENDA DE MERCADORIAS", "3101", "VENDA DE MERCADORIAS", "3.01.01.01.01", 1000000.00]]
}
```

- `linhas`: **todas** as linhas do `dre`, na ordem: `[ordem, descricao, tipo, valor, dependencias]`.
  - `tipo`: `"R"` se a linha da tool for `RESULTADO`, `"C"` se for `CONTAS`.
  - `dependencias`: só nas linhas `"R"`. É o `dependeDe` da linha, escrito como `ordem` + sinal, separados por vírgula
    (ex.: `[{"ordem":6,"sinal":"+"},{"ordem":7,"sinal":"-"}]` vira `"6+,7-"`). Nas linhas `"C"`, `""`.
- `contas`: todas as contas de `contasAbertas`, como `[descrição da linha, conta, descrição da conta, conta referencial, valor]`.
  A descrição da linha tem que ser **igual** à da lista `linhas`.
- `variaveis` (opcional): ver a seção 4.

## 3. Gerar

```
python gerar_planilha.py entrada.json DRE_<periodo>_simulacao.xlsx
```

O script (na pasta desta skill) usa `openpyxl`. Se houver LibreOffice, ele já recalcula e grava os valores.
Se aparecer erro de linha ou conta, confira a seção 2: quase sempre é uma descrição de linha diferente entre
`linhas` e `contas`.

## 4. Linhas que acompanham a receita

A planilha traz a coluna K "Acompanha a receita? (S/N)". Com **S**, a linha varia na mesma proporção da receita bruta
simulada. Assim, ao subir a venda em 10%, os impostos sobre venda, o CMV, as comissões e as despesas com cartão sobem
junto, e o resultado fica realista. Pessoal, aluguel e demais despesas fixas ficam em **N**.

O padrão marca como S: devolução, desconto sobre a venda, ICMS, ISS, COFINS, PIS, Simples, CMV, comissões,
faturamento e cobrança, cartão. O cliente edita a coluna K na própria planilha. Para mudar o padrão de um cliente,
acrescente `"variaveis": ["(-) ICMS", "(-) CMV", ...]` na entrada (nomes iguais aos do `dre`, só estas viram S).

## 5. Entregar

1. Se houver conector do Google Drive ou do OneDrive/SharePoint com permissão de gravar, salve o arquivo lá.
   Caso contrário, entregue o arquivo para download.
2. Diga ao usuário, em poucas linhas:
   - as células amarelas são as editáveis: na aba **Contas** (conta a conta) e na aba **DRE** (linha inteira);
   - o **Real** nunca muda; o **Simulado** recalcula, e a coluna K controla o que acompanha a receita;
   - a conferência com o ERP, na aba DRE, tem que mostrar 0.
3. Ofereça: "Se quiser, mande a planilha de volta e eu analiso a sua simulação." O arquivo continua do cliente.

## 6. Depois: orçamento

Se o usuário quiser **orçamento do próximo mês**, ofereça montar a partir do histórico: chame o `dre` com
`colunas = MES` (12 a 24 meses fechados) e proponha valores por linha (média dos últimos meses mais a variação que o
usuário indicar). Mostre de onde saiu cada número. Não prometa previsão: é uma regra simples e visível.

## Regras

- Nunca escreva no ERP e nunca invente valor. Só os números da tool `dre`.
- Um mês com aviso de contabilidade aberta não é definitivo.
- Receitas positivas, custos e despesas negativos: a planilha segue o mesmo sinal. O usuário digita custos negativos.
