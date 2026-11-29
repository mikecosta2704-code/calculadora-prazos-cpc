"""
Calculadora de Prazos Processuais (CPC/2015)
--------------------------------------------
Calcula o vencimento de prazos em dias úteis seguindo as regras do CPC:

- art. 219: prazos processuais contam só dias úteis;
- art. 224: exclui o dia do começo e inclui o do vencimento;
- Lei 11.419/2006, art. 4º, §§ 3º e 4º: a publicação no Diário eletrônico
  considera-se feita no primeiro dia útil seguinte ao da disponibilização,
  e o prazo começa no primeiro dia útil seguinte ao da publicação;
- art. 220: o curso dos prazos fica suspenso de 20 de dezembro a 20 de janeiro.

Feriados nacionais e os móveis (Carnaval, Sexta-feira Santa, Corpus Christi)
são calculados sozinhos. Feriados estaduais, municipais e dias sem expediente
do tribunal entram por um arquivo de feriados extras.

ATENÇÃO: ferramenta de apoio. Sempre confira o calendário oficial do tribunal.

Uso:
    python prazos.py 2026-03-02 15
    python prazos.py 2026-03-02 15 --feriados feriados_rj.txt
    python prazos.py --lote intimacoes.xlsx -o prazos.xlsx
"""

import argparse
from datetime import date, timedelta
from pathlib import Path

FERIADOS_FIXOS = {
    (1, 1): "Confraternização Universal",
    (4, 21): "Tiradentes",
    (5, 1): "Dia do Trabalho",
    (9, 7): "Independência",
    (10, 12): "Nossa Senhora Aparecida",
    (11, 2): "Finados",
    (11, 15): "Proclamação da República",
    (11, 20): "Consciência Negra",
    (12, 25): "Natal",
}


def pascoa(ano):
    """Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = (h + l - 7 * m + 114) % 31 + 1
    return date(ano, mes, dia)


def feriados_do_ano(ano):
    """Feriados nacionais + datas móveis em que os tribunais costumam não ter expediente."""
    feriados = {date(ano, m, d): nome for (m, d), nome in FERIADOS_FIXOS.items()}
    p = pascoa(ano)
    feriados[p - timedelta(days=48)] = "Carnaval (segunda)"
    feriados[p - timedelta(days=47)] = "Carnaval (terça)"
    feriados[p - timedelta(days=2)] = "Sexta-feira Santa"
    feriados[p + timedelta(days=60)] = "Corpus Christi"
    return feriados


def ler_feriados_extras(caminho):
    """Arquivo texto, uma data por linha: 2026-04-23 São Jorge (RJ)."""
    extras = {}
    if caminho:
        for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#"):
                data_txt, _, nome = linha.partition(" ")
                extras[date.fromisoformat(data_txt)] = nome or "Feriado local"
    return extras


class Calendario:
    def __init__(self, extras=None):
        self.extras = extras or {}
        self._cache = {}

    def motivo_sem_contagem(self, dia):
        """Devolve por que o dia não conta, ou None se é dia útil."""
        if dia.weekday() >= 5:
            return "fim de semana"
        if (dia.month == 12 and dia.day >= 20) or (dia.month == 1 and dia.day <= 20):
            return "recesso forense (art. 220 CPC)"
        if dia.year not in self._cache:
            self._cache[dia.year] = feriados_do_ano(dia.year)
        return self._cache[dia.year].get(dia) or self.extras.get(dia)

    def proximo_dia_util(self, dia):
        dia += timedelta(days=1)
        while self.motivo_sem_contagem(dia):
            dia += timedelta(days=1)
        return dia


def calcular_prazo(disponibilizacao, dias_uteis, calendario):
    """Retorna publicação, início, vencimento e o passo a passo da contagem."""
    publicacao = calendario.proximo_dia_util(disponibilizacao)
    inicio = calendario.proximo_dia_util(publicacao)

    passos, dia, contados = [], inicio, 0
    while True:
        motivo = calendario.motivo_sem_contagem(dia)
        if motivo:
            passos.append((dia, None, motivo))
        else:
            contados += 1
            passos.append((dia, contados, ""))
            if contados == dias_uteis:
                break
        dia += timedelta(days=1)

    return {"disponibilizacao": disponibilizacao, "publicacao": publicacao,
            "inicio": inicio, "vencimento": dia, "dias": dias_uteis, "passos": passos}


DIAS_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


def fmt(d):
    return f"{d:%d/%m/%Y} ({DIAS_SEMANA[d.weekday()]})"


def imprimir(r, detalhado=True):
    print(f"Disponibilização no Diário: {fmt(r['disponibilizacao'])}")
    print(f"Publicação considerada:     {fmt(r['publicacao'])}")
    print(f"Início da contagem:         {fmt(r['inicio'])}")
    print(f"Prazo:                      {r['dias']} dias úteis")
    print(f"VENCIMENTO:                 {fmt(r['vencimento'])}")
    if detalhado:
        print("\nContagem dia a dia:")
        for dia, n, motivo in r["passos"]:
            print(f"  {fmt(dia)}  " + (f"dia {n}" if n else f"não conta: {motivo}"))


def processar_lote(entrada, saida, calendario):
    """Planilha com colunas: processo, disponibilizacao, dias (e opcional: ato)."""
    import pandas as pd
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill

    df = pd.read_excel(entrada)
    df.columns = [str(c).strip().lower() for c in df.columns]
    linhas = []
    for _, row in df.iterrows():
        r = calcular_prazo(pd.to_datetime(row["disponibilizacao"]).date(), int(row["dias"]), calendario)
        linhas.append({"Processo": row["processo"], "Ato": row.get("ato", ""),
                       "Disponibilização": r["disponibilizacao"], "Publicação": r["publicacao"],
                       "Início": r["inicio"], "Dias úteis": r["dias"], "Vencimento": r["vencimento"],
                       "Dias corridos até vencer": (r["vencimento"] - date.today()).days})
    out = pd.DataFrame(linhas).sort_values("Vencimento")
    out.to_excel(saida, index=False, sheet_name="Prazos")

    wb = load_workbook(saida)
    ws = wb["Prazos"]
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for col in "CDEG":
        for cell in ws[col][1:]:
            cell.number_format = "DD/MM/YYYY"
    urgente = PatternFill("solid", fgColor="FFD84A")
    for row in ws.iter_rows(min_row=2):
        if row[7].value is not None and 0 <= row[7].value <= 3:
            for cell in row:
                cell.fill = urgente
    for col, w in zip("ABCDEFGH", (28, 22, 16, 13, 13, 11, 14, 24)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    wb.save(saida)
    print(f"{len(out)} prazos calculados -> {saida} (vencendo em até 3 dias destacados)")


def main():
    ap = argparse.ArgumentParser(description="Calcula prazos processuais em dias úteis (CPC/2015).")
    ap.add_argument("disponibilizacao", nargs="?", help="Data de disponibilização no Diário (AAAA-MM-DD)")
    ap.add_argument("dias", nargs="?", type=int, help="Prazo em dias úteis (ex.: 15)")
    ap.add_argument("--feriados", help="Arquivo com feriados locais / dias sem expediente")
    ap.add_argument("--lote", help="Planilha .xlsx com várias intimações")
    ap.add_argument("-o", "--saida", default="prazos.xlsx")
    ap.add_argument("--resumo", action="store_true", help="Não mostrar a contagem dia a dia")
    a = ap.parse_args()

    cal = Calendario(ler_feriados_extras(a.feriados))
    if a.lote:
        processar_lote(a.lote, a.saida, cal)
    elif a.disponibilizacao and a.dias:
        imprimir(calcular_prazo(date.fromisoformat(a.disponibilizacao), a.dias, cal), not a.resumo)
    else:
        ap.error("informe DATA e DIAS, ou use --lote planilha.xlsx")


if __name__ == "__main__":
    main()
