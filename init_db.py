import os
import pymysql
from urllib.parse import urlparse

# Pega a URL do Railway
db_url = os.getenv("DATABASE_URL")
# Parse da URL
url = urlparse(db_url)

conexao = pymysql.connect(
    host=url.hostname,
    user=url.username,
    password=url.password,
    database=url.path[1:],  # remove a barra inicial
    port=url.port or 3306,
    connect_timeout=10
)

cursor = conexao.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS jovens (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(255),
        idade INT
    )
""")
conexao.commit()
cursor.close()
conexao.close()
print("✅ Tabelas criadas com sucesso!")
