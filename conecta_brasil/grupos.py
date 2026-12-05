# === Funções de União e Busca para o algoritmo de Kruskal ===
def encontrar_grupo(pai, municipio):
    while pai[municipio] != municipio:
        pai[municipio] = pai[pai[municipio]]
        municipio = pai[municipio]
        
    return municipio

# === Função que une dois grupos de municípios ===
def unir_grupos(pai, tamanho, a, b):
    grupo_1 = encontrar_grupo(pai, a)
    grupo_2 = encontrar_grupo(pai, b)

    if grupo_1 == grupo_2:
        return False

    if tamanho[grupo_1] < tamanho[grupo_2]:
        grupo_1, grupo_2 = grupo_2, grupo_1

    pai[grupo_2] = grupo_1
    tamanho[grupo_1] += tamanho[grupo_2]
    
    return True

# === Função que verifica se dois municípios estão conectados ===
def is_conectados(pai, a, b):
    if a < 1 or a >= len(pai) or b < 1 or b >= len(pai):
        raise ValueError("Os municípios devem estar entre 1 e N.")
    
    return encontrar_grupo(pai, a) == encontrar_grupo(pai, b)

# === Função que lista os grupos de municípios ===
def listar_grupos(pai):
    grupos = {}
    for municipio in range(1, len(pai)):
        grupo = encontrar_grupo(pai, municipio)
        if grupo not in grupos:
            grupos[grupo] = []
        grupos[grupo].append(municipio)
    return grupos
