"""Testes com casos conferidos à mão. Rode com: python -m pytest -q"""

from datetime import date

from prazos import Calendario, calcular_prazo, pascoa

cal = Calendario()


def test_pascoa_anos_conhecidos():
    assert pascoa(2025) == date(2025, 4, 20)
    assert pascoa(2026) == date(2026, 4, 5)
    assert pascoa(2027) == date(2027, 3, 28)


def test_prazo_simples_15_dias():
    # disponibilizado seg 02/03/2026 -> publicado ter 03/03 -> começa qua 04/03
    r = calcular_prazo(date(2026, 3, 2), 15, cal)
    assert r["publicacao"] == date(2026, 3, 3)
    assert r["inicio"] == date(2026, 3, 4)
    assert r["vencimento"] == date(2026, 3, 24)


def test_disponibilizacao_na_sexta():
    # sex 06/03 -> publicação seg 09/03 -> início ter 10/03; 5 dias úteis -> seg 16/03
    r = calcular_prazo(date(2026, 3, 6), 5, cal)
    assert r["publicacao"] == date(2026, 3, 9)
    assert r["inicio"] == date(2026, 3, 10)
    assert r["vencimento"] == date(2026, 3, 16)


def test_pula_sexta_feira_santa_e_tiradentes():
    # seg 30/03/2026: publicação 31/03, início 01/04; 03/04 Sexta Santa e 21/04 Tiradentes não contam
    r = calcular_prazo(date(2026, 3, 30), 15, cal)
    assert r["inicio"] == date(2026, 4, 1)
    assert r["vencimento"] == date(2026, 4, 23)


def test_recesso_forense_suspende():
    # qua 16/12/2026 -> publicação 17/12 -> início 18/12 (dia 1); 19/12 sáb;
    # 20/12 a 20/01 suspenso; volta qui 21/01/2027 (dia 2)
    r = calcular_prazo(date(2026, 12, 16), 5, cal)
    assert r["inicio"] == date(2026, 12, 18)
    assert r["vencimento"] == date(2027, 1, 26)


def test_feriado_local():
    rj = Calendario({date(2026, 4, 23): "São Jorge (RJ)"})
    r = calcular_prazo(date(2026, 3, 30), 15, rj)
    assert r["vencimento"] == date(2026, 4, 24)
