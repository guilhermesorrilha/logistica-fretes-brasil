# Sistema de Simulação de Fretes e Entregas - Logística Brasil

## Integrantes do Grupo

- Kevin Carvalho — RM 561459  
- Luiz Antonio — RM 562142  
- Nicolas Barnabe — RM 561997  
- Yan Breno — RM 566412  
- Guilherme Sorrilha — RM 563825

## Descrição
Sistema em Python que simula a priorização de cargas para despacho, considerando custo, prazo e criticidade (perecibilidade). Desenvolvido como checkpoint da disciplina, utilizando estruturas de dados fundamentais.

## Estruturas de Dados Utilizadas

| Estrutura | Uso no Projeto |
|-----------|---------------|
| **DataFrame** | Leitura do CSV e manipulação tabular dos dados |
| **Tuplas** | Armazenamento imutável dos dados fixos de cada entrega (id, origem, destino, tipo) |
| **Lista** | Coleção ordenável de entregas e valores de frete |
| **Dicionário** | Acesso O(1) aos detalhes de cada entrega por ID |
| **Deque** | Fila FIFO de despacho com inserção/remoção O(1) |

## Conceitos Aplicados

- **Ordenação (Timsort):** `sorted()` e `sort_values()` — O(n log n)
- **Recursão:** soma acumulada dos valores de frete
- **Big O:** análise de complexidade de cada operação
- **Gráficos:** 3 visualizações com matplotlib

## Como Executar

```bash
pip install pandas matplotlib
python sistema_logistica.py
```

## Arquivos

- `sistema_logistica.py` — código principal
- `relatorio_logistica.pdf` — relatório explicativo com gráficos
- `README.md` — este arquivo
- `Check_point_1_dados_logistica_RA_final impar.csv` — dados de entrada

## Gráficos Gerados

1. **Priorização de Entregas** — barras horizontais com score (vermelho = urgente)
2. **Valor do Frete** — comparativo de custo por entrega
3. **Composição do Score** — barras empilhadas mostrando peso de cada critério