Medidas

```dax
0. Total Vendas = SUM ( 'Vendas'[Valor Total] )
```

```dax
1. Média Móvel 3M =
    AVERAGEX (
        WINDOW (
            -2, REL,
            0, REL,
            ALLSELECTED (
                'Calendário'[Mês-Ano],
                'Calendário'[Ano-Mês]
            ),
            ORDERBY ('Calendário'[Ano-Mês], ASC )
        ),
        [0. Total Vendas]
    )
```

```dax
2. Acumulado no período selecionado =
    SUMX (
        WINDOW (
            1, ABS,
            0, REL,
            ALLSELECTED (
                'Calendário'[Mês-Ano],
                'Calendário'[Ano-Mês]
            ),
            ORDERBY ( 'Calendário'[Ano-Mês], ASC )
        ),
        [0. Total Vendas]
    )

```

```dax
3. Acumulado no período do ano =
    SUMX (
        WINDOW (
            1, ABS,
            0, REL,
            ALLSELECTED (
                'Calendário'[Ano],
                'Calendário'[Mês-Ano],
                'Calendário'[Ano-Mês]
            ),
            ORDERBY ( 'Calendário'[Ano-Mês], ASC ),
            PARTITIONBY ( 'Calendário'[Ano] )
        ),
        [0. Total Vendas]
    )
```

```dax
4. % Pareto Produto =
VAR ProdutosComVendas =
    ADDCOLUMNS (
        ALLSELECTED ( 'Produto'[Cód. Produto] ),
        "@TotalVendas", [0. Total Vendas]
    )

VAR VendasAcumuladas =
    SUMX (
        WINDOW (
            1, ABS,
            0, REL,
            ProdutosComVendas,
            ORDERBY ( [@TotalVendas], DESC )
        ),
        [@TotalVendas]
    )

VAR TotalVendasSelecionadas =
    SUMX (
        ProdutosComVendas,
        [@TotalVendas]
    )

RETURN
    DIVIDE ( VendasAcumuladas, TotalVendasSelecionadas )
```
