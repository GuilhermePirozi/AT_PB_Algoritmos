from grupos import listar_grupos

# === Função que gera o relatório final ===
def gerar_relatorio(municipios, disponiveis, selecionadas, descartadas, custo_disponivel, custo_total, quantidade_grupos, pai, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("=== CONECTA BRASIL ===\n\n")
        arquivo.write(f"Municípios analisados: {municipios}\n")
        arquivo.write(f"Conexões disponíveis: {disponiveis}\n\n")
        arquivo.write("Conexões selecionadas:\n\n")

        for custo, a, b in selecionadas:
            arquivo.write(f"{a} - {b} | Custo: {custo}\n")

        arquivo.write("\n------------------------------\n\n")
        arquivo.write(f"Total de conexões: {len(selecionadas)}\n")
        arquivo.write(f"Conexões descartadas: {descartadas}\n")
        arquivo.write(f"Custo de todas as conexões: {custo_disponivel}\n\n")

        if quantidade_grupos == 1:
            economia = custo_disponivel - custo_total
            percentual = 0
            if custo_disponivel > 0:
                percentual = economia / custo_disponivel * 100
            percentual_formatado = f"{percentual:.2f}".replace(".", ",")

            arquivo.write(f"Custo total: {custo_total}\n")
            arquivo.write(f"Economia obtida: {economia}\n")
            arquivo.write(f"Economia percentual: {percentual_formatado}%\n\n")
            arquivo.write("Situação: REDE COMPLETAMENTE CONECTADA\n")
        else:
            arquivo.write(f"Custo da infraestrutura parcial: {custo_total}\n\n")
            arquivo.write("Situação: PROJETO INVIÁVEL — REDE DESCONECTADA\n")
            arquivo.write("Não é possível interligar todos os municípios com as conexões disponíveis.\n")
            arquivo.write("Grupos que permaneceram isolados:\n")
            grupos = listar_grupos(pai)
            for representante in grupos:
                arquivo.write(f"Grupo {representante}: {grupos[representante]}\n")

# === Função que registra os resultados de um cenário no resumo dos experimentos ===
def registrar_resultado(arquivo, nome, municipios, disponiveis, selecionadas, custo_total, descartadas, quantidade_grupos, tempo_execucao, memoria_consumida, pai):
    tempo_formatado = f"{tempo_execucao:.6f}"
    memoria_formatada = f"{memoria_consumida:.3f}"

    arquivo.write(f"=== CENÁRIO {nome} ===\n\n")
    arquivo.write(f"Municípios analisados: {municipios}\n")
    arquivo.write(f"Conexões disponíveis: {disponiveis}\n")
    arquivo.write(f"Tempo total de processamento: {tempo_formatado} segundos\n")
    arquivo.write(f"Pico de memória Python: {memoria_formatada} MiB\n")
    arquivo.write(f"Conexões selecionadas: {selecionadas}\n")
    arquivo.write(f"Conexões descartadas: {descartadas}\n")
    arquivo.write(f"Grupos independentes restantes: {quantidade_grupos}\n")

    if quantidade_grupos == 1:
        arquivo.write(f"Custo final da infraestrutura: {custo_total}\n")
        arquivo.write("Situação: REDE COMPLETAMENTE CONECTADA\n")
    else:
        arquivo.write(f"Custo da infraestrutura parcial: {custo_total}\n")
        arquivo.write("Situação: PROJETO INVIÁVEL - REDE DESCONECTADA\n")
        arquivo.write("Grupos que permaneceram isolados:\n")
        grupos = listar_grupos(pai)
        for representante in grupos:
            arquivo.write(f"Grupo {representante}: {grupos[representante]}\n")

    arquivo.write("\n\n\n")
