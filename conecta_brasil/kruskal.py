from grupos import encontrar_grupo, unir_grupos

# === Função que seleciona as conexões usando o algoritmo de Kruskal e registra o histórico ===
def selecionar_conexoes(n, conexoes, caminho_historico):
    pai = list(range(n + 1))
    tamanho = [1] * (n + 1)
    selecionadas = []
    custo_total = 0
    quantidade_grupos = n

    conexoes.sort()

    with open(caminho_historico, "w", encoding="utf-8") as historico:
        for custo, a, b in conexoes:
            grupo_a = encontrar_grupo(pai, a)
            grupo_b = encontrar_grupo(pai, b)

            if unir_grupos(pai, tamanho, a, b):
                selecionadas.append((custo, a, b))
                custo_total += custo
                quantidade_grupos -= 1

                historico.write(f"Conexão: {a} - {b}\n")
                historico.write(f"Custo: {custo}\n")
                historico.write(f"Grupos unidos (representantes anteriores): {grupo_a} e {grupo_b}\n")
                grupo_final = encontrar_grupo(pai, a)
                historico.write(f"Representante após a união: {grupo_final}\n")
                historico.write(f"Grupos independentes restantes: {quantidade_grupos}\n\n")

    return pai, selecionadas, custo_total, quantidade_grupos
