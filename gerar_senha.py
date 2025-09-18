from werkzeug.security import generate_password_hash
senha_hash = generate_password_hash("admin123")
print(senha_hash)
