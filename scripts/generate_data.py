import os
import time
from datetime import date, timedelta

import numpy as np

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

MESES_NOME = [
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
]
MESES_ABREV = [
    "Jan",
    "Fev",
    "Mar",
    "Abr",
    "Mai",
    "Jun",
    "Jul",
    "Ago",
    "Set",
    "Out",
    "Nov",
    "Dez",
]

START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 7, 7)  # data atual

# ─── helpers ──────────────────────────────────────────────────────────────────


def all_dates_in_range(start: date, end: date):
    """Retorna lista de strings YYYY-MM-DD de start até end inclusive."""
    dates = []
    cur = start
    while cur <= end:
        dates.append(cur.strftime("%Y-%m-%d"))
        cur += timedelta(days=1)
    return dates


# ─── CALENDÁRIO ───────────────────────────────────────────────────────────────


def gen_calendario():
    path = os.path.join(DATA_DIR, "calendario.csv")
    t0 = time.time()
    print("Gerando calendario.csv...", end=" ", flush=True)

    rows = ["Data;Mês;Número do mês;Ano;Mês-Ano;Ano-Mês\n"]
    cur = START_DATE
    while cur <= END_DATE:
        m = cur.month
        y = cur.year
        rows.append(
            f"{cur.strftime('%Y-%m-%d')};"
            f"{MESES_NOME[m - 1]};"
            f"{m};"
            f"{y};"
            f"{MESES_ABREV[m - 1]}-{str(y)[2:]};"
            f"{y}{m:02d}\n"
        )
        cur += timedelta(days=1)

    with open(path, "w", encoding="utf-8-sig") as f:
        f.writelines(rows)

    print(f"OK  — {len(rows) - 1} linhas  ({time.time() - t0:.2f}s)")


# ─── PRODUTO ──────────────────────────────────────────────────────────────────


def gen_produto() -> dict:
    """Gera produto.csv e retorna {código: preço} para uso em gen_vendas."""
    path = os.path.join(DATA_DIR, "produto.csv")
    t0 = time.time()
    print("Gerando produto.csv...", end=" ", flush=True)

    rng = np.random.default_rng(42)
    codes = np.arange(10001, 10101, dtype=np.int32)  # 100 produtos: 10001..10100
    n = len(codes)
    cats = rng.integers(1, 6, n, dtype=np.int8)  # CAT001..CAT005
    prices = np.round(rng.uniform(2500.0, 9000.0, n), 2)

    rows = ["Cód. Produto;Descrição;Categoria;Preço Unitário\n"]
    for i in range(n):
        c = int(codes[i])
        rows.append(f"{c};PROD{c};CAT{int(cats[i]):03d};{prices[i]:.2f}\n")

    with open(path, "w", encoding="utf-8-sig") as f:
        f.writelines(rows)

    print(f"OK  — {n} linhas  ({time.time() - t0:.2f}s)")

    return {int(codes[i]): float(prices[i]) for i in range(n)}


# ─── VENDAS ───────────────────────────────────────────────────────────────────


def gen_vendas(price_map: dict):
    path = os.path.join(DATA_DIR, "vendas.csv")
    t0 = time.time()
    TOTAL = 100_000
    BASE_ID = 1_000_000
    BASE_PROD = 10001
    print(f"Gerando vendas.csv ({TOTAL:,} registros)...", end=" ", flush=True)

    rng = np.random.default_rng(7)

    date_arr = np.array(all_dates_in_range(START_DATE, END_DATE))
    n_dates = len(date_arr)

    # Gera e ordena por data para IDs cronológicos
    di = rng.integers(0, n_dates, TOTAL, dtype=np.int16)
    prods = rng.integers(
        BASE_PROD, BASE_PROD + 100, TOTAL, dtype=np.int32
    )  # 10001..10100
    qtdes = rng.integers(1, 4, TOTAL, dtype=np.int8)

    order = np.argsort(di, kind="stable")
    di, prods, qtdes = di[order], prods[order], qtdes[order]
    del order

    # Lookup de preços via array indexado por (código - BASE_PROD)
    price_arr = np.array([price_map[BASE_PROD + i] for i in range(100)])
    valores = np.round(price_arr[prods - BASE_PROD] * qtdes, 2)

    ids = np.arange(BASE_ID, BASE_ID + TOTAL, dtype=np.int32)
    dates = date_arr[di]

    rows = ["ID Venda;Data Venda;Cód. Produto;Qtde. Vendida;Valor Total\n"]
    for i in range(TOTAL):
        rows.append(
            f"{ids[i]};{dates[i]};{int(prods[i])};{int(qtdes[i])};{valores[i]:.2f}\n"
        )

    with open(path, "w", encoding="utf-8-sig") as f:
        f.writelines(rows)

    size_kb = os.path.getsize(path) / 1024
    print(f"OK  — {TOTAL:,} linhas  {size_kb:.0f} KB  ({time.time() - t0:.2f}s)")


# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"Destino: {DATA_DIR}\n")

    gen_calendario()
    price_map = gen_produto()
    gen_vendas(price_map)

    print("\nTodos os arquivos gerados com sucesso!")
