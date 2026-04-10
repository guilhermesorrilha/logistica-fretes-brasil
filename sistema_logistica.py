import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import deque
import os

# ============================================================
# 1. LEITURA DOS DADOS COM DATAFRAME (pandas)
# ============================================================
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Check_point_1_dados_logistica_RA_final impar.csv")
df = pd.read_csv(CSV_PATH)
print("=== DataFrame original ===")
print(df.to_string(index=False))
print()

# ============================================================
# 2. ARMAZENAMENTO EM ESTRUTURAS DIVERSAS
# ============================================================

# --- Lista de tuplas (id, origem, destino, tipo_carga) ---
# Tuplas são imutáveis: boas para dados fixos de cada entrega
lista_tuplas = [
    (row.entrega_id, row.origem, row.destino, row.tipo_carga)
    for _, row in df.iterrows()
]
print("=== Lista de Tuplas (dados fixos) ===")
for t in lista_tuplas:
    print(f"  Entrega {t[0]}: {t[1]} -> {t[2]} | {t[3]}")
print()

# --- Dicionário: entrega_id -> detalhes completos ---
# Acesso O(1) por id
dicionario_entregas = {
    row.entrega_id: {
        "origem": row.origem,
        "destino": row.destino,
        "tipo_carga": row.tipo_carga,
        "peso_kg": row.peso_kg,
        "valor_frete": row.valor_frete,
        "prazo_dias": row.prazo_dias,
        "prioridade_cliente": row.prioridade_cliente,
        "situacao_rota": row.situacao_rota,
        "transportadora": row.transportadora,
    }
    for _, row in df.iterrows()
}
print("=== Dicionário (acesso O(1) por id) ===")
for eid, info in dicionario_entregas.items():
    print(f"  ID {eid}: {info['tipo_carga']} | R${info['valor_frete']} | {info['prazo_dias']}d")
print()

# ============================================================
# 3. CÁLCULO DO SCORE DE PRIORIDADE
# ============================================================
# Critérios:
#   - Menor prazo = mais urgente
#   - Alimento = mais crítico (perecível / prazo de validade)
#   - VIP = prioridade do cliente
#   - Rota crítica = penalização extra
# Score menor = maior prioridade (será processado primeiro)

CRITICIDADE_CARGA = {"Alimento": 1, "Eletronico": 2, "Roupas": 3}
PESO_CLIENTE = {"vip": 0, "normal": 2}
PESO_ROTA = {"critica": 0, "atencao": 1, "livre": 3}


def calcular_score(row):
    """Retorna score numérico; menor = mais prioritário."""
    score = (
        row["prazo_dias"]                          # prazo curto = urgente
        + CRITICIDADE_CARGA.get(row["tipo_carga"], 3)  # alimento = perecível
        + PESO_CLIENTE.get(row["prioridade_cliente"], 2)
        + PESO_ROTA.get(row["situacao_rota"], 2)
    )
    return score


df["score_prioridade"] = df.apply(calcular_score, axis=1)

print("=== Score de Prioridade (menor = mais urgente) ===")
print(df[["entrega_id", "tipo_carga", "prazo_dias", "prioridade_cliente",
          "situacao_rota", "score_prioridade"]].to_string(index=False))
print()

# ============================================================
# 4. ORDENAÇÃO POR PRIORIDADE (Timsort - O(n log n))
# ============================================================
# Ordenamos a lista de IDs pelo score usando sorted() do Python (Timsort)
ids_ordenados = sorted(
    df["entrega_id"].tolist(),
    key=lambda eid: dicionario_entregas[eid]["prazo_dias"]  # critério primário
)

# Ordenação mais completa via DataFrame
df_ordenado = df.sort_values("score_prioridade").reset_index(drop=True)
print("=== Entregas ordenadas por prioridade ===")
print(df_ordenado[["entrega_id", "tipo_carga", "score_prioridade"]].to_string(index=False))
print()

# ============================================================
# 5. FILA DE DESPACHO COM DEQUE
# ============================================================
# Deque permite inserção/remoção O(1) nas duas pontas.
# Usamos como fila FIFO para simular despacho na ordem de prioridade.
fila_despacho = deque()
for _, row in df_ordenado.iterrows():
    fila_despacho.append((row.entrega_id, row.tipo_carga, row.score_prioridade))

print("=== Simulação de Despacho (deque FIFO) ===")
etapa = 1
while fila_despacho:
    entrega = fila_despacho.popleft()  # O(1)
    print(f"  Etapa {etapa}: Despachando entrega {entrega[0]} "
          f"({entrega[1]}) | score={entrega[2]}")
    etapa += 1
print()

# ============================================================
# 6. RECURSÃO: cálculo do custo acumulado das entregas
# ============================================================
def custo_acumulado_recursivo(lista_fretes, indice=0):
    """
    Soma recursiva dos valores de frete. O(n) chamadas.
    Caso base: índice == tamanho da lista.
    """
    if indice == len(lista_fretes):
        return 0  # caso base
    return lista_fretes[indice] + custo_acumulado_recursivo(lista_fretes, indice + 1)


fretes = df_ordenado["valor_frete"].tolist()  # lista simples
total_recursivo = custo_acumulado_recursivo(fretes)
print(f"=== Custo total (recursão): R$ {total_recursivo} ===")
print()

# ============================================================
# 7. GERAÇÃO DE GRÁFICOS
# ============================================================
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graficos")
os.makedirs(OUT_DIR, exist_ok=True)

# --- Gráfico 1: Score de prioridade por entrega ---
fig, ax = plt.subplots(figsize=(8, 4))
cores = ["#e74c3c" if s <= 6 else "#f39c12" if s <= 8 else "#27ae60"
         for s in df_ordenado["score_prioridade"]]
ax.barh(
    [f"Entrega {eid}" for eid in df_ordenado["entrega_id"]],
    df_ordenado["score_prioridade"],
    color=cores,
)
ax.set_xlabel("Score de Prioridade (menor = mais urgente)")
ax.set_title("Priorização de Entregas")
ax.invert_yaxis()
fig.tight_layout()
fig.savefig(f"{OUT_DIR}/grafico_prioridade.png", dpi=150)
plt.close(fig)

# --- Gráfico 2: Valor do frete por entrega ---
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(
    [f"E{eid}" for eid in df_ordenado["entrega_id"]],
    df_ordenado["valor_frete"],
    color="#3498db",
)
ax.set_ylabel("Valor do Frete (R$)")
ax.set_title("Valor do Frete por Entrega")
fig.tight_layout()
fig.savefig(f"{OUT_DIR}/grafico_frete.png", dpi=150)
plt.close(fig)

# --- Gráfico 3: Composição do score (stacked bar) ---
fig, ax = plt.subplots(figsize=(8, 4))
labels = [f"E{eid}" for eid in df_ordenado["entrega_id"]]
componentes = {
    "Prazo": df_ordenado["prazo_dias"].values,
    "Criticidade": [CRITICIDADE_CARGA.get(t, 3) for t in df_ordenado["tipo_carga"]],
    "Cliente": [PESO_CLIENTE.get(p, 2) for p in df_ordenado["prioridade_cliente"]],
    "Rota": [PESO_ROTA.get(r, 2) for r in df_ordenado["situacao_rota"]],
}
bottom = [0] * len(labels)
colors_stack = ["#e74c3c", "#f39c12", "#2ecc71", "#9b59b6"]
for (nome, vals), cor in zip(componentes.items(), colors_stack):
    ax.bar(labels, vals, bottom=bottom, label=nome, color=cor)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_ylabel("Pontos")
ax.set_title("Composição do Score de Prioridade")
ax.legend()
fig.tight_layout()
fig.savefig(f"{OUT_DIR}/grafico_composicao.png", dpi=150)
plt.close(fig)

print(f"Gráficos salvos em {OUT_DIR}/")
print()

# ============================================================
# 8. ANÁLISE DE COMPLEXIDADE (Big O)
# ============================================================
print("=== Análise de Complexidade (Big O) ===")
print("  Acesso ao dicionário por id:          O(1)")
print("  Ordenação (Timsort):                  O(n log n)")
print("  Inserção/remoção deque (popleft):      O(1)")
print("  Soma recursiva dos fretes:             O(n)")
print("  Iteração para calcular scores:         O(n)")
print()
print("Execução concluída com sucesso!")
