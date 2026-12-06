import hashlib
import math
import sys

DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"
POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"

# === Função que calcula o tamanho do vetor de bits e a quantidade de funções de hash ===
def calcular_parametros(quantidade_esperada, taxa_alarmes_falsos):
    if quantidade_esperada < 1:
        raise ValueError("A quantidade esperada de registros deve ser positiva.")
    if taxa_alarmes_falsos <= 0 or taxa_alarmes_falsos >= 1:
        raise ValueError("A taxa de alarmes falsos deve ser maior que 0% e menor que 100%.")

    quantidade_bits = math.ceil(-quantidade_esperada * math.log(taxa_alarmes_falsos) / (math.log(2) ** 2))
    quantidade_hashes = max(1, round(quantidade_bits / quantidade_esperada * math.log(2)))

    return quantidade_bits, quantidade_hashes

# === Função que cria o filtro de Bloom ===
def criar_filtro(quantidade_esperada, taxa_alarmes_falsos):
    quantidade_bits, quantidade_hashes = calcular_parametros(quantidade_esperada, taxa_alarmes_falsos)

    bits = bytearray((quantidade_bits + 7) // 8)

    filtro = {
        "bits": bits,
        "quantidade_bits": quantidade_bits,
        "quantidade_hashes": quantidade_hashes,
        "quantidade_esperada": quantidade_esperada,
        "taxa_alarmes_falsos": taxa_alarmes_falsos,
        "elementos": 0
    }
    
    return filtro

# === Função que calcula as x posições de um identificador no vetor de bits ===
def calcular_posicoes(filtro, identificador):
    resumo = hashlib.blake2b(identificador.encode("utf-8"), digest_size=16).digest()

    # A técnica de hash duplo é usada para gerar x posições a partir de dois hashes.
    hash_1 = int.from_bytes(resumo[:8], "big")
    hash_2 = int.from_bytes(resumo[8:], "big") | 1

    quantidade_bits = filtro["quantidade_bits"]
    posicoes = []
    for i in range(filtro["quantidade_hashes"]):
        posicoes.append((hash_1 + i * hash_2) % quantidade_bits)

    return posicoes

# === Função que adiciona um identificador ao filtro ===
def adicionar_id(filtro, identificador):
    bits = filtro["bits"]

    # Dessa forma ele não sobreescreve bits já ligados
    for posicao in calcular_posicoes(filtro, identificador):
        bits[posicao // 8] = bits[posicao // 8] | (1 << (posicao % 8))

    filtro["elementos"] += 1

# === Função que consulta um identificador no filtro ===
def consultar_id(filtro, identificador):
    bits = filtro["bits"]

    for posicao in calcular_posicoes(filtro, identificador):
        if (bits[posicao // 8] & (1 << (posicao % 8))) == 0:
            return DEFINITIVAMENTE_DESCONHECIDO

    return POSSIVELMENTE_CONHECIDO

# === Função que retorna a memória ocupada pelo vetor de bits, em bytes ===
def calcular_memoria(filtro):
    return sys.getsizeof(filtro["bits"])
