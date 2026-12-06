import os
import time

from banco import carregar_banco, existe_no_banco
from entrada import (atualizar_quantidade_esperada, contar_identificadores, ler_configuracao, ler_identificadores, validar_identificador)
from filtro_bloom import DEFINITIVAMENTE_DESCONHECIDO, adicionar_id, calcular_memoria, consultar_id, criar_filtro
from relatorios import gerar_relatorio, registrar_monitoramento

# === Função que adiciona todos os identificadores do arquivo histórico ao filtro ===
def carregar_filtro(filtro, caminho_historico):
    for identificador in ler_identificadores(caminho_historico):
        adicionar_id(filtro, identificador)

    if filtro["elementos"] == 0:
        raise ValueError("O arquivo histórico não possui identificadores.")

# === Função que classifica um identificador e faz a verificação definitiva quando necessário ===
def classificar_identificador(filtro, conexao, identificador):
    classificacao = consultar_id(filtro, identificador)

    if classificacao == DEFINITIVAMENTE_DESCONHECIDO:
        return classificacao, "DISPENSADA"
    if existe_no_banco(conexao, identificador):
        return classificacao, "ENCONTRADO"

    return classificacao, "NÃO_ENCONTRADO"

# === Função que processa o arquivo de consultas em lote e registra o monitoramento ===
def processar_consultas(filtro, conexao, caminho_consultas, caminho_saida, caminho_monitoramento, intervalo_monitoramento):
    processadas = 0
    dispensadas = 0
    encontrados = 0
    alarmes_falsos = 0

    with open(caminho_saida, "w", encoding="utf-8") as saida, open(caminho_monitoramento, "w", encoding="utf-8") as monitoramento:
        monitoramento.write("=== MONITORAMENTO DAS CONSULTAS ===\n\n")

        for identificador in ler_identificadores(caminho_consultas):
            classificacao, verificacao = classificar_identificador(filtro, conexao, identificador)
            processadas += 1

            if verificacao == "DISPENSADA":
                dispensadas += 1
            elif verificacao == "ENCONTRADO":
                encontrados += 1
            else:
                alarmes_falsos += 1

            saida.write(f"{identificador}\n")
            saida.write(f"Classificação: {classificacao}\n")
            saida.write(f"Verificação definitiva: {verificacao}\n\n")

            if processadas % intervalo_monitoramento == 0:
                registrar_monitoramento(monitoramento, processadas, dispensadas, encontrados + alarmes_falsos, alarmes_falsos)

        if processadas % intervalo_monitoramento != 0:
            registrar_monitoramento(monitoramento, processadas, dispensadas, encontrados + alarmes_falsos, alarmes_falsos)

    return processadas, dispensadas, encontrados, alarmes_falsos

# === Função principal que executa a aplicação ===
def executar_aplicacao(caminho_historico, caminho_consultas, pasta_saida, quantidade_esperada, taxa_alarmes_falsos, intervalo_monitoramento, conexao=None):
    os.makedirs(pasta_saida, exist_ok=True)
    caminho_saida = os.path.join(pasta_saida, "saida_consultas.txt")
    caminho_monitoramento = os.path.join(pasta_saida, "monitoramento.txt")
    caminho_relatorio = os.path.join(pasta_saida, "relatorio.txt")

    filtro = criar_filtro(quantidade_esperada, taxa_alarmes_falsos)

    inicio = time.perf_counter()
    carregar_filtro(filtro, caminho_historico)
    tempo_carga_filtro = time.perf_counter() - inicio

    tempo_carga_banco = 0
    if conexao is None:
        inicio = time.perf_counter()
        conexao = carregar_banco(os.path.join(pasta_saida, "historico.db"), caminho_historico)
        tempo_carga_banco = time.perf_counter() - inicio

    inicio = time.perf_counter()
    processadas, dispensadas, encontrados, alarmes_falsos = processar_consultas(filtro, conexao, caminho_consultas, caminho_saida, caminho_monitoramento, intervalo_monitoramento)
    tempo_consultas = time.perf_counter() - inicio

    realmente_desconhecidos = dispensadas + alarmes_falsos
    taxa_observada = 0
    if realmente_desconhecidos > 0:
        taxa_observada = alarmes_falsos / realmente_desconhecidos

    metricas = {
        "quantidade_esperada": quantidade_esperada,
        "taxa_desejada": taxa_alarmes_falsos,
        "quantidade_bits": filtro["quantidade_bits"],
        "quantidade_hashes": filtro["quantidade_hashes"],
        "memoria_filtro": calcular_memoria(filtro),
        "registros_historicos": filtro["elementos"],
        "tempo_carga_filtro": tempo_carga_filtro,
        "tempo_carga_banco": tempo_carga_banco,
        "tempo_consultas": tempo_consultas,
        "consultas_processadas": processadas,
        "consultas_dispensadas": dispensadas,
        "verificacoes_definitivas": encontrados + alarmes_falsos,
        "encontrados": encontrados,
        "alarmes_falsos": alarmes_falsos,
        "realmente_desconhecidos": realmente_desconhecidos,
        "taxa_observada": taxa_observada
    }

    gerar_relatorio(metricas, caminho_relatorio)

    return filtro, conexao, metricas

# === Função que permite ao usuário consultar identificadores individualmente ===
def consultar_identificadores(filtro, conexao):
    while True:
        try:
            identificador = input("\nDigite um identificador para consultar (ou 0 para sair): ").strip().upper()
        except EOFError:
            break

        if identificador == "0":
            break

        try:
            validar_identificador(identificador)
        except ValueError as erro:
            print(f"Consulta inválida: {erro}")
            continue

        classificacao, verificacao = classificar_identificador(filtro, conexao, identificador)
        print(identificador)
        print(f"Classificação: {classificacao}")
        print(f"Verificação definitiva: {verificacao}")

# === Função principal que inicia a aplicação e faz as validações necessárias ===
def main():
    caminho_configuracao = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

    try:
        configuracao = ler_configuracao(caminho_configuracao)
        if not os.path.exists(configuracao["arquivo_historico"]):
            raise OSError("Arquivo histórico não encontrado. Execute primeiro: python gerador_dados.py")

        quantidade_arquivo = contar_identificadores(configuracao["arquivo_historico"])
        if quantidade_arquivo == 0:
            raise ValueError("O arquivo histórico não possui identificadores.")
        
        atualizar_quantidade_esperada(caminho_configuracao, quantidade_arquivo)

        print("Carregando os registros históricos e processando as consultas...")
        filtro, conexao, _ = executar_aplicacao( configuracao["arquivo_historico"], configuracao["arquivo_consultas"], configuracao["pasta_saida"], quantidade_arquivo, configuracao["taxa_alarmes_falsos_percentual"] / 100, configuracao["intervalo_monitoramento"] )
    except (OSError, ValueError) as erro:
        print(f"Erro: {erro}")
        return 1

    with open(os.path.join(configuracao["pasta_saida"], "relatorio.txt"), "r", encoding="utf-8") as arquivo:
        print()
        print(arquivo.read())
    print(f"Classificações, monitoramento e relatório salvos em: {configuracao['pasta_saida']}")

    consultar_identificadores(filtro, conexao)
    conexao.close()

    return 0

if __name__ == "__main__":
    main()
