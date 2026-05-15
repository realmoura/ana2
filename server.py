from flask import Flask
from flask import request
from flask import jsonify
from flask import send_from_directory
from flask import redirect
from flask import session

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import json
import os
import re
import secrets
import logging

# ==========================================
# APP
# ==========================================

app = Flask(__name__)

app.secret_key = secrets.token_hex(32)

# ==========================================
# LOGS
# ==========================================

logging.basicConfig(

    filename="security.log",

    level=logging.INFO,

    format="%(asctime)s | %(message)s"
)

# ==========================================
# RATE LIMIT
# ==========================================

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["30 per minute"]
)

# ==========================================
# REGEX
# ==========================================

EMAIL_REGEX = r'^[^@]+@[^@]+\.[^@]+$'
PHONE_REGEX = r'^[0-9()+\-\s]{8,20}$'

# ==========================================
# LOGIN PAGE
# ==========================================

@app.route("/")
def login_page():

    if session.get("logado"):
        return redirect("/site")

    return send_from_directory(".", "login.html")

# ==========================================
# SITE PRINCIPAL
# ==========================================

@app.route("/site")
def site():

    if not session.get("logado"):
        return redirect("/")

    return send_from_directory(".", "index.html")

# ==========================================
# CSS
# ==========================================

@app.route("/style.css")
def style():

    return send_from_directory(".", "style.css")

# ==========================================
# JS
# ==========================================

@app.route("/script.js")
def script():

    return send_from_directory(".", "script.js")

# ==========================================
# API LOGIN
# ==========================================

@app.route("/api/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():

    data = request.json

    nome = data.get("nome", "").strip()
    email = data.get("email", "").strip()
    telefone = data.get("telefone", "").strip()

    # ======================================
    # VALIDAÇÕES
    # ======================================

    if len(nome) < 3:

        return jsonify({
            "erro":"Nome inválido"
        }), 400

    if not re.match(EMAIL_REGEX, email):

        return jsonify({
            "erro":"Email inválido"
        }), 400

    if not re.match(PHONE_REGEX, telefone):

        return jsonify({
            "erro":"Telefone inválido"
        }), 400

    # ======================================
    # USUÁRIO
    # ======================================

    usuario = {

        "nome":nome,
        "email":email,
        "telefone":telefone,
        "ip":request.remote_addr

    }

    logging.info(f"NOVO LOGIN: {usuario}")

    # ======================================
    # JSON
    # ======================================

    arquivo = "usuarios.json"

    if os.path.exists(arquivo):

        with open(arquivo, "r", encoding="utf-8") as f:
            usuarios = json.load(f)

    else:

        usuarios = []

    usuarios.append(usuario)

    with open(arquivo, "w", encoding="utf-8") as f:

        json.dump(
            usuarios,
            f,
            indent=4,
            ensure_ascii=False
        )

    # ======================================
    # LOGIN
    # ======================================

    session["logado"] = True

    return jsonify({
        "sucesso":True
    })

# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

# ==========================================
# EXECUÇÃO
# ==========================================

if __name__ == "__main__":

    print("""

=========================================
 SAIF SECURE SYSTEM ONLINE
=========================================

✔ Login protegido
✔ Sessão protegida
✔ Captura de contatos
✔ Proteção contra spam
✔ Backend Flask
✔ Logs de segurança

=========================================

    """)

    app.run(
        host="0.0.0.0",
        port=3000,
        debug=False
    )