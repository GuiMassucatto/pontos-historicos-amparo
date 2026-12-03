from getpass import getpass

from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import Administrador

app = create_app()

with app.app_context():
    if Administrador.query.first():
        print("Já existe um administrador cadastrado.")
    else:
        usuario = input("Nome de usuário: ").strip()
        senha = getpass("Crie uma senha: ")
        confirmacao = getpass("Confirme a senha: ")

        if not usuario:
            print("O usuário não pode ficar vazio.")
        elif len(senha) < 12:
            print("Use uma senha com pelo menos 12 caracteres.")
        elif senha != confirmacao:
            print("As senhas não são iguais.")
        else:
            administrador = Administrador(
                usuario=usuario,
                senha_hash=generate_password_hash(senha)
            )

            db.session.add(administrador)
            db.session.commit()

            print("Administrador cadastrado com sucesso!")