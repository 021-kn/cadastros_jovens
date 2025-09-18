from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

# Carrega variáveis de ambiente do .env local (não usado no Railway)
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback123")  # Usar env variable

# -------------------- CONEXÃO COM O BANCO --------------------
def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", 3306)),
        charset="utf8mb4"
    )

# -------------------- LOGIN --------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_user = request.form["login"]
        senha = request.form["senha"]

        conexao = get_db_connection()
        cursor = conexao.cursor()
        cursor.execute("SELECT senha, nome FROM usuarios WHERE login=%s", (login_user,))
        usuario = cursor.fetchone()
        cursor.close()
        conexao.close()

        if usuario:
            senha_armazenada, nome = usuario
            if check_password_hash(senha_armazenada, senha):
                session["usuario"] = login_user
                session["nome"] = nome
                return redirect(url_for("dashboard"))
            else:
                flash("Senha incorreta!")
        else:
            flash("Usuário não encontrado!")

    return render_template("login.html")

# -------------------- DASHBOARD --------------------
@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", nome=session["nome"])

# -------------------- LOGOUT --------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# -------------------- DECORATOR PARA USUÁRIOS AUTORIZADOS --------------------
def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrap(*args, **kwargs):
        if "usuario" not in session:
            flash("Você precisa estar logado!")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrap

# -------------------- CADASTRO DE JOVENS --------------------
@app.route("/cadastrar_jovem", methods=["GET", "POST"])
@login_required
def cadastrar_jovem():
    if request.method == "POST":
        nome = request.form["nome"]
        telefone = request.form["telefone"]
        email = request.form["email"]
        endereco = request.form["endereco"]
        data_nascimento = request.form["data_nascimento"]

        conexao = get_db_connection()
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO jovens (nome, telefone, email, endereco, data_nascimento)
            VALUES (%s, %s, %s, %s, %s)
        """, (nome, telefone, email, endereco, data_nascimento))
        conexao.commit()
        cursor.close()
        conexao.close()

        flash("Jovem cadastrado com sucesso!")
        return redirect(url_for("listar_jovens"))

    return render_template("cadastrar_jovem.html")

# -------------------- LISTAR JOVENS --------------------
@app.route("/listar_jovens")
@login_required
def listar_jovens():
    conexao = get_db_connection()
    cursor = conexao.cursor()
    cursor.execute("SELECT id, nome, telefone, email, endereco, data_nascimento FROM jovens")
    jovens = cursor.fetchall()
    cursor.close()
    conexao.close()

    return render_template("listar_jovens.html", jovens=jovens)

# -------------------- EDITAR JOVEM --------------------
@app.route("/editar_jovem/<int:id>", methods=["GET", "POST"])
@login_required
def editar_jovem(id):
    conexao = get_db_connection()
    cursor = conexao.cursor()
    cursor.execute("SELECT id, nome, telefone, email, endereco, data_nascimento FROM jovens WHERE id=%s", (id,))
    jovem = cursor.fetchone()

    if request.method == "POST":
        nome = request.form["nome"]
        telefone = request.form["telefone"]
        email = request.form["email"]
        endereco = request.form["endereco"]
        data_nascimento = request.form["data_nascimento"]

        cursor.execute("""
            UPDATE jovens
            SET nome=%s, telefone=%s, email=%s, endereco=%s, data_nascimento=%s
            WHERE id=%s
        """, (nome, telefone, email, endereco, data_nascimento, id))
        conexao.commit()
        cursor.close()
        conexao.close()

        flash("Jovem atualizado com sucesso!")
        return redirect(url_for("listar_jovens"))

    cursor.close()
    conexao.close()
    return render_template("editar_jovem.html", jovem=jovem)

# -------------------- EXCLUIR JOVEM --------------------
@app.route("/excluir_jovem/<int:id>")
@login_required
def excluir_jovem(id):
    conexao = get_db_connection()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM jovens WHERE id=%s", (id,))
    conexao.commit()
    cursor.close()
    conexao.close()

    flash("Jovem excluído com sucesso!")
    return redirect(url_for("listar_jovens"))

# -------------------- RODAR APP --------------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
