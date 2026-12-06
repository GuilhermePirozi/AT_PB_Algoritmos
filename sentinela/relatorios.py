# === Função que formata um número decimal com vírgula ===
def formatar_decimal(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")

# === Função que converte bytes para MiB ===
def converter_mib(quantidade_bytes):
    return quantidade_bytes / (1024 * 1024)

# === Função que registra o andamento das consultas no arquivo de monitoramento ===
def registrar_monitoramento(arquivo, processadas, dispensadas, verificacoes, alarmes_falsos):
    arquivo.write(f"Consultas processadas: {processadas}\n")
    arquivo.write(f"Verificações dispensadas: {dispensadas}\n")
    arquivo.write(f"Verificações definitivas realizadas: {verificacoes}\n")
    arquivo.write(f"Alarmes falsos até agora: {alarmes_falsos}\n\n")

# === Função que gera o relatório final da execução ===
def gerar_relatorio(metricas, caminho):
    memoria_filtro = converter_mib(metricas["memoria_filtro"])

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("=== SENTINELA CYBERSECURITY - RELATÓRIO DE EXECUÇÃO ===\n\n")

        arquivo.write("Configuração:\n")
        arquivo.write(f"Quantidade esperada de registros: {metricas['quantidade_esperada']}\n")
        arquivo.write(f"Taxa desejada de alarmes falsos: {formatar_decimal(metricas['taxa_desejada'] * 100, 3)}%\n")
        arquivo.write(f"Tamanho do vetor de bits (m): {metricas['quantidade_bits']} bits\n")
        arquivo.write(f"Funções de hash (k): {metricas['quantidade_hashes']}\n\n")

        arquivo.write("Memória:\n")
        arquivo.write(f"Filtro de Bloom: {formatar_decimal(memoria_filtro, 3)} MiB ({metricas['memoria_filtro']} bytes)\n\n")

        arquivo.write("Desempenho:\n")
        arquivo.write(f"Registros históricos processados: {metricas['registros_historicos']}\n")
        arquivo.write(f"Tempo de carga do filtro: {formatar_decimal(metricas['tempo_carga_filtro'], 3)} segundos\n")
        arquivo.write(f"Tempo de carga do SQLite: {formatar_decimal(metricas['tempo_carga_banco'], 3)} segundos\n")
        arquivo.write(f"Tempo das consultas: {formatar_decimal(metricas['tempo_consultas'], 3)} segundos\n\n")

        arquivo.write("Qualidade das classificações:\n")
        arquivo.write(f"Consultas processadas: {metricas['consultas_processadas']}\n")
        arquivo.write(f"Classificadas como DEFINITIVAMENTE_DESCONHECIDO (dispensadas): {metricas['consultas_dispensadas']}\n")
        arquivo.write(f"Classificadas como POSSIVELMENTE_CONHECIDO (verificações definitivas): {metricas['verificacoes_definitivas']}\n")
        arquivo.write(f"Encontradas no histórico: {metricas['encontrados']}\n")
        arquivo.write(f"Alarmes falsos (não encontradas no histórico): {metricas['alarmes_falsos']}\n")
        arquivo.write(f"Identificadores realmente desconhecidos: {metricas['realmente_desconhecidos']}\n")
        arquivo.write(f"Taxa observada de alarmes falsos: {formatar_decimal(metricas['taxa_observada'] * 100, 3)}%\n")

# === Função que registra os resultados de um cenário no resumo dos experimentos ===
def registrar_resultado(arquivo, nome, metricas):
    memoria_filtro = converter_mib(metricas["memoria_filtro"])

    arquivo.write(f"=== CENÁRIO {nome} ===\n\n")
    arquivo.write(f"Quantidade esperada de registros: {metricas['quantidade_esperada']}\n")
    arquivo.write(f"Registros carregados: {metricas['registros_historicos']}\n")
    arquivo.write(f"Taxa desejada de alarmes falsos: {formatar_decimal(metricas['taxa_desejada'] * 100, 3)}%\n")
    arquivo.write(f"Vetor de bits (m): {metricas['quantidade_bits']} bits | Funções de hash (k): {metricas['quantidade_hashes']}\n")
    arquivo.write(f"Memória do filtro: {formatar_decimal(memoria_filtro, 3)} MiB ({metricas['memoria_filtro']} bytes)\n")
    arquivo.write(f"Tempo de carga do filtro: {formatar_decimal(metricas['tempo_carga_filtro'], 3)} segundos\n")
    arquivo.write(f"Tempo das consultas: {formatar_decimal(metricas['tempo_consultas'], 3)} segundos\n")
    arquivo.write(f"Consultas dispensadas: {metricas['consultas_dispensadas']}\n")
    arquivo.write(f"Verificações definitivas: {metricas['verificacoes_definitivas']}\n")
    arquivo.write(f"Encontradas no histórico: {metricas['encontrados']}\n")
    arquivo.write(f"Alarmes falsos: {metricas['alarmes_falsos']}\n")
    arquivo.write(f"Taxa observada de alarmes falsos: {formatar_decimal(metricas['taxa_observada'] * 100, 3)}%\n")
    arquivo.write("\n\n")

# === Função que escreve a tabela comparativa dos cenários ===
def registrar_tabela(arquivo, resultados):
    colunas = ["Cenário", "Taxa desejada", "Memória (MiB)", "k", "Carga (s)", "Consultas (s)", "Dispensadas", "Verificações", "Alarmes falsos", "Taxa observada"]
    larguras = [8, 14, 14, 4, 10, 14, 12, 13, 15, 15]

    arquivo.write("=== TABELA COMPARATIVA ===\n\n")

    linha = ""
    for coluna, largura in zip(colunas, larguras):
        linha += coluna.ljust(largura)
    arquivo.write(linha.rstrip() + "\n")
    arquivo.write("-" * sum(larguras) + "\n")

    for nome, metricas in resultados:
        valores = [
            nome,
            formatar_decimal(metricas["taxa_desejada"] * 100, 3) + "%",
            formatar_decimal(converter_mib(metricas["memoria_filtro"]), 3),
            str(metricas["quantidade_hashes"]),
            formatar_decimal(metricas["tempo_carga_filtro"], 3),
            formatar_decimal(metricas["tempo_consultas"], 3),
            str(metricas["consultas_dispensadas"]),
            str(metricas["verificacoes_definitivas"]),
            str(metricas["alarmes_falsos"]),
            formatar_decimal(metricas["taxa_observada"] * 100, 3) + "%"
        ]

        linha = ""
        for valor, largura in zip(valores, larguras):
            linha += valor.ljust(largura)
        arquivo.write(linha.rstrip() + "\n")

    arquivo.write("\n\n")
