#!/usr/bin/env python3
"""Gera a planilha de simulacao do DRE (Excel/Google Sheets) a partir da resposta da tool `dre` do OndB.

Uso:  python gerar_planilha.py entrada.json saida.xlsx

entrada.json (valores copiados da tool `dre` com abrir_linhas = ["TODAS"], nada calculado a mao):
{
  "titulo":  "DRE com simulação · Agosto/2026 · Consolidado",
  "linhas":  [[ordem, "DESCRICAO", "R" ou "C", valor, "2+,3-"], ...],   # R = subtotal (tipo RESULTADO), C = contas;
                                                                         # o ultimo campo e o dependeDe do subtotal ("" nas linhas C)
  "contas":  [["DESCRICAO DA LINHA", "codigo", "descricao da conta", "conta referencial", valor], ...],
  "variaveis": ["(-) ICMS", ...]    # opcional: linhas que acompanham a receita; sem isso, usa o padrao abaixo
}

Planilha: aba DRE (Real | Variação % | Valor fixo | Simulado | Diferença | % da receita bruta | ERP | conferência | S/N)
e aba Contas (simulação conta a conta). Totais sao formulas com a regra do ERP (dependeDe).
"""
import json
import re
import subprocess
import shutil
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

# linhas que, por padrao, acompanham a receita (impostos sobre venda, devolucao, desconto, CMV, comissao, cartao)
PADRAO_VARIAVEL = re.compile(
    r"DEVOLU|DESCONTO NA VENDA|ICMS|\bISS\b|COFINS|\bPIS\b|SIMPLES|\bCMV\b|CUSTO DAS MERC|COMISS|FATURAMENTO E COBRAN|CART[AÃ]O",
    re.I,
)
FONTE = "Arial"
NUM = "#,##0.00;(#,##0.00);-"
PCT = "0.0%;(0.0%);-"


def main(entrada, saida):
    dados = json.loads(Path(entrada).read_text(encoding="utf-8"))
    linhas = dados["linhas"]
    contas = dados["contas"]
    ordens = [l[0] for l in linhas]
    info = {l[0]: dict(desc=l[1], tipo=l[2], erp=l[3], deps=parse_deps(l[4] if len(l) > 4 else "")) for l in linhas}

    primeira = ordens[0]
    receita = descendentes(primeira, info)  # linhas que formam a receita bruta: nunca escalam com ela
    variaveis = set(v.upper() for v in dados.get("variaveis") or [])

    azul = Font(name=FONTE, color="0000FF")
    norm = Font(name=FONTE)
    negrito = Font(name=FONTE, bold=True)
    branco = Font(name=FONTE, bold=True, color="FFFFFF")
    amarelo = PatternFill("solid", fgColor="FFFF99")
    cab = PatternFill("solid", fgColor="1F3864")
    total = PatternFill("solid", fgColor="D9E1F2")
    fino = Side(style="thin", color="999999")

    wb = Workbook()
    ws = wb.active
    ws.title = "DRE"
    ws["A1"] = dados.get("titulo", "DRE com simulação")
    ws["A1"].font = Font(name=FONTE, bold=True, size=14)
    for avis in dados.get("avisos") or []:
        pass
    ws["A3"] = ("Como usar: (1) na aba Contas, simule cada conta em 'Variação %' ou 'Valor fixo simulado' (mesmo sinal do Real: "
                "custos e despesas negativos); (2) aqui no DRE, 'Variação %' e 'Valor fixo simulado' ajustam a linha inteira. "
                "O Real nunca muda. Coluna K = 'S': a linha varia na mesma proporção da receita bruta simulada (impostos, CMV, "
                "comissões, cartão); 'N' = fica fixa. Células amarelas são as editáveis; os totais são fórmulas. Fonte: OndB (ERP/BI).")
    ws["A3"].font = norm
    ws.merge_cells("A3:K3")
    ws["A3"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[3].height = 48

    cabecalho = ["Linha", "Real", "Variação %", "Valor fixo simulado", "Simulado", "Diferença", "% Rec. Bruta (Real)",
                 "% Rec. Bruta (Simulado)", "Valor ERP (conferência)", "Dif. vs ERP", "Acompanha a receita? (S/N)"]
    H = 5
    for i, h in enumerate(cabecalho, 1):
        c = ws.cell(H, i, h)
        c.font = branco
        c.fill = cab
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[H].height = 34
    linha_de = {o: H + 1 + i for i, o in enumerate(ordens)}
    R0 = linha_de[primeira]
    ultima = linha_de[ordens[-1]]

    for o in ordens:
        r = linha_de[o]
        d = info[o]
        ws.cell(r, 1, rotulo(d["desc"]))
        if d["tipo"] == "C":
            ws.cell(r, 2, f"=SUMIF(Contas!$A:$A,$A{r},Contas!$E:$E)")
            for col in (3, 4):
                ws.cell(r, col).fill = amarelo
                ws.cell(r, col).font = azul
            ws.cell(r, 3).number_format = PCT
            e = f'=IF(D{r}<>"",D{r},SUMIF(Contas!$A:$A,$A{r},Contas!$H:$H)*(1+N(C{r}))'
            if o not in receita:
                e += f'*IF(K{r}="S",IF($B${R0}=0,1,$E${R0}/$B${R0}),1)'
                var = d["desc"].upper() in variaveis if variaveis else bool(PADRAO_VARIAVEL.search(d["desc"]))
                ws.cell(r, 11, "S" if var else "N")
                ws.cell(r, 11).fill = amarelo
                ws.cell(r, 11).font = azul
                ws.cell(r, 11).alignment = Alignment(horizontal="center")
            ws.cell(r, 5, e + ")")
            for col in (1, 2, 5, 6, 7, 8, 10):
                ws.cell(r, col).font = norm
        else:
            for col, letra in ((2, "B"), (5, "E")):
                ws.cell(r, col, "=" + formula_soma(d["deps"], linha_de, letra))
            for col in range(1, 12):
                ws.cell(r, col).font = negrito
                ws.cell(r, col).fill = total
        ws.cell(r, 6, f"=E{r}-B{r}")
        ws.cell(r, 7, f"=IF($B${R0}=0,0,B{r}/$B${R0})")
        ws.cell(r, 8, f"=IF($E${R0}=0,0,E{r}/$E${R0})")
        ws.cell(r, 9, d["erp"])
        ws.cell(r, 9).font = Font(name=FONTE, color="0000FF", bold=d["tipo"] == "R")
        ws.cell(r, 10, f"=ROUND(B{r}-I{r},2)")
        for col in (2, 4, 5, 6, 9, 10):
            ws.cell(r, col).number_format = NUM
        for col in (7, 8):
            ws.cell(r, col).number_format = PCT
        for col in range(1, 12):
            ws.cell(r, col).border = Border(bottom=fino)

    ws.cell(ultima + 2, 1, "Conferência: soma das diferenças vs ERP (deve ser 0)").font = negrito
    ws.cell(ultima + 2, 10, f"=SUMPRODUCT(ABS(J{R0}:J{ultima}))").number_format = NUM
    ws.cell(ultima + 3, 1, "Resultado final: Simulado − Real").font = negrito
    ws.cell(ultima + 3, 10, f"=F{ultima}").number_format = NUM
    for col, w in zip("ABCDEFGHIJK", [46, 17, 12, 18, 17, 17, 14, 14, 18, 13, 18]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "B6"

    wc = wb.create_sheet("Contas")
    for i, h in enumerate(["Linha do DRE", "Conta", "Descrição", "Conta referencial", "Valor (Real)", "Variação %",
                           "Valor fixo simulado", "Valor simulado"], 1):
        c = wc.cell(1, i, h)
        c.font = branco
        c.fill = cab
    for n, (linha, conta, desc, ref, valor) in enumerate(contas, 2):
        wc.cell(n, 1, rotulo(linha)).font = norm
        wc.cell(n, 2, conta).font = norm
        wc.cell(n, 3, desc).font = norm
        wc.cell(n, 4, ref).font = norm
        wc.cell(n, 5, valor).font = norm
        wc.cell(n, 5).number_format = NUM
        wc.cell(n, 6).number_format = PCT
        wc.cell(n, 7).number_format = NUM
        for col in (6, 7):
            wc.cell(n, col).fill = amarelo
            wc.cell(n, col).font = azul
        wc.cell(n, 8, f'=IF(G{n}<>"",G{n},E{n}*(1+N(F{n})))').font = norm
        wc.cell(n, 8).number_format = NUM
    for col, w in zip("ABCDEFGH", [46, 12, 50, 20, 18, 12, 18, 18]):
        wc.column_dimensions[col].width = w
    wc.freeze_panes = "A2"

    wb.calculation.fullCalcOnLoad = True
    wb.save(saida)
    recalcular(saida)
    print("Gerado:", saida)


def parse_deps(texto):
    deps = []
    for parte in [p.strip() for p in str(texto or "").split(",") if p.strip()]:
        deps.append((int(parte[:-1]), -1 if parte[-1] == "-" else 1))
    return deps


def formula_soma(deps, linha_de, letra):
    if not deps:
        return "0"
    saida = ""
    for ordem, sinal in deps:
        saida += ("-" if sinal < 0 else ("+" if saida else "")) + f"{letra}{linha_de[ordem]}"
    return saida


def descendentes(raiz, info):
    achados, pilha = set(), [raiz]
    while pilha:
        for ordem, _ in info[pilha.pop()]["deps"]:
            if ordem not in achados:
                achados.add(ordem)
                pilha.append(ordem)
    return achados


def rotulo(desc):
    # texto que comeca com "=" vira formula no Excel: "= RECEITA LÍQUIDA" -> "(=) RECEITA LÍQUIDA"
    return "(=)" + desc[1:] if desc.startswith("=") else desc


def recalcular(arquivo):
    """Se houver LibreOffice, recalcula e grava os valores calculados (previsualizadores nao calculam formulas)."""
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return
    pasta = Path(arquivo).resolve().parent
    tmp = pasta / "_recalc"
    tmp.mkdir(exist_ok=True)
    try:
        subprocess.run([exe, "--headless", "--convert-to", "xlsx", "--outdir", str(tmp), str(arquivo)],
                       check=True, capture_output=True, timeout=120)
        Path(tmp / Path(arquivo).name).replace(arquivo)
    except Exception as erro:  # nao impede a entrega: o Excel/Sheets calculam ao abrir
        print("Aviso: não consegui recalcular com o LibreOffice:", erro)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
