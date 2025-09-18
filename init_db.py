import pymysql
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente (útil localmente)
load_dotenv()

def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", 3306)),
        charset="utf8mb4"
    )

def init_db():
    conexao = get_db_connection()
    cursor = conexao.cursor()

    # -------------------- Tabela de usuários --------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(255) NOT NULL,
        login VARCHAR(100) NOT NULL UNIQUE,
        senha VARCHAR(255) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)

    # -------------------- Tabela de jovens --------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jovens (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(255) NOT NULL,
        telefone VARCHAR(50),
        email VARCHAR(255),
        endereco VARCHAR(255),
        data_nascimento DATE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)

    conexao.commit()
    cursor.close()
    conexao.close()
    print("✅ Tabelas criadas com sucesso!")

if __name__ == "__main__":
    init_db()
