import os
import sqlite3

from entrada import ler_identificadores

# === Função que cria o banco SQLite com os registros históricos (verificação definitiva) ===
def carregar_banco(caminho_banco, caminho_historico):
    if os.path.exists(caminho_banco):
        os.remove(caminho_banco)

    conexao = sqlite3.connect(caminho_banco)
    conexao.execute("PRAGMA journal_mode = OFF")
    conexao.execute("PRAGMA synchronous = OFF")

    conexao.execute("CREATE TABLE historico (identificador TEXT PRIMARY KEY) WITHOUT ROWID")

    registros = ((identificador,) for identificador in ler_identificadores(caminho_historico))
    conexao.executemany("INSERT OR IGNORE INTO historico (identificador) VALUES (?)", registros)
    conexao.commit()

    return conexao

# === Função que verifica se um identificador está no banco ===
def existe_no_banco(conexao, identificador):
    cursor = conexao.execute("SELECT 1 FROM historico WHERE identificador = ?", (identificador,))
    return cursor.fetchone() is not None

