# Calculadora de Prazos Processuais (CPC/2015)

<sub>🇺🇸 Brazilian court deadline calculator: counts business days under the Brazilian Civil Procedure Code, skipping weekends, national and movable holidays, local holidays and the court recess (Dec 20 – Jan 20). Single deadline or a whole spreadsheet at once.</sub>

Contar prazo na mão é onde mais acontece erro em escritório: esquecer um feriado, contar o dia da publicação, não lembrar do recesso. Esta ferramenta calcula o vencimento em **dias úteis**, mostra a **contagem dia a dia** (para conferir) e processa **uma planilha inteira de intimações** de uma vez, destacando o que vence nos próximos 3 dias.

## Regras aplicadas

| Regra | Base |
|---|---|
| Prazos contados só em dias úteis | CPC, art. 219 |
| Exclui o dia do começo, inclui o do vencimento | CPC, art. 224 |
| Publicação = 1º dia útil após a disponibilização no Diário eletrônico; prazo começa no 1º dia útil seguinte | Lei 11.419/2006, art. 4º, §§ 3º e 4º |
| Suspensão de 20/12 a 20/01 | CPC, art. 220 |
| Feriados nacionais, Carnaval, Sexta-feira Santa e Corpus Christi | Calculados automaticamente para qualquer ano (Páscoa por algoritmo) |
| Feriados estaduais, municipais e dias sem expediente do tribunal | Arquivo de feriados extras (`--feriados`) |

> ⚠️ Ferramenta de apoio. Prazos em dias corridos, prazos em dobro e regras próprias de cada justiça (trabalhista, juizados, penal) não estão cobertos. **Confira sempre o calendário oficial do tribunal.**

## Exemplo: um prazo

```
$ python prazos.py 2026-12-16 5

Disponibilização no Diário: 16/12/2026 (qua)
Publicação considerada:     17/12/2026 (qui)
Início da contagem:         18/12/2026 (sex)
Prazo:                      5 dias úteis
VENCIMENTO:                 26/01/2027 (ter)

Contagem dia a dia:
  18/12/2026 (sex)  dia 1
  19/12/2026 (sáb)  não conta: fim de semana
  21/12/2026 (seg)  não conta: recesso forense (art. 220 CPC)
  ...
  21/01/2027 (qui)  dia 2
  ...
  26/01/2027 (ter)  dia 5
```

## Exemplo: planilha de intimações

Monte um Excel com as colunas `processo`, `ato`, `disponibilizacao`, `dias` (veja `intimacoes_exemplo.xlsx`) e rode:

```bash
python prazos.py --lote intimacoes_exemplo.xlsx -o prazos.xlsx --feriados feriados_exemplo.txt
```

Sai uma planilha ordenada por vencimento, com publicação, início, vencimento e quantos dias faltam. **Os que vencem em até 3 dias ficam destacados em amarelo.**

## Como usar

```bash
pip install -r requirements.txt

python prazos.py 2026-03-02 15                       # um prazo
python prazos.py 2026-03-02 15 --resumo              # só o resultado
python prazos.py 2026-03-02 15 --feriados feriados_exemplo.txt
python -m pytest -q                                  # roda os testes
```

## Testes

`test_prazos.py` traz casos conferidos à mão: prazo simples, disponibilização na sexta, Sexta-feira Santa + Tiradentes no meio do prazo, prazo atravessando o recesso forense e feriado local. A data da Páscoa é conferida contra anos conhecidos.

## Tech

Python · pandas · openpyxl · pytest

---

Desenvolvido a partir da experiência com automações num escritório de advocacia. **Quer controle de prazos automatizado no seu escritório?** Entre em contato.
