import os
import uuid
import qrcode
import re

from io import BytesIO
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont
from urllib.parse import urlparse, parse_qs
from app import storage
from werkzeug.utils import secure_filename
from app.storage import gerar_url_upload, obter_url_publica
from dotenv import load_dotenv
from flask import (Flask, render_template, request, redirect, url_for, flash, session, send_file)
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import (LoginManager, login_user, logout_user, login_required)
from werkzeug.security import check_password_hash
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[]
)

from app import models

@login_manager.user_loader
def carregar_administrador(administrador_id):
    return db.session.get(models.Administrador, int(administrador_id))

def extrair_id_youtube(url):
    try:
        parsed = urlparse(url.strip())

        if parsed.scheme not in {"http", "https"}:
            return None

        host = (parsed.hostname or "").lower()

        if host in {"youtu.be", "www.youtu.be"}:
            video_id = parsed.path.strip("/").split("/")[0]

        elif host in {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "music.youtube.com"
        }:
            if parsed.path == "/watch":
                video_id = parse_qs(parsed.query).get("v", [""])[0]

            elif parsed.path.startswith(("/embed/", "/shorts/", "/live/")):
                video_id = parsed.path.split("/")[2]

            else:
                return None

        else:
            return None

        if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            return video_id

        return None

    except (ValueError, IndexError):
        return None

def create_app():
    app = Flask(__name__)

    secret_key = os.getenv("SECRET_KEY")
    database_url = os.getenv("DATABASE_URL")

    if not secret_key:
        raise RuntimeError("A variável SECRET_KEY não foi configurada.")

    if not database_url:
        raise RuntimeError("A variável DATABASE_URL não foi configurada.")

    app.config.update(
        SECRET_KEY=secret_key,
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,

        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("APP_ENV") == "production",
    )

    csrf = CSRFProtect()
    csrf.init_app(app)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    limiter.init_app(app)
    @app.after_request
    def adicionar_cabecalhos_seguranca(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        return response

    login_manager.login_view = "login"

    @app.route("/")
    def inicio():
        return render_template("inicio.html")

    @app.route("/login", methods=["GET", "POST"])
    @limiter.limit("5 per minute", methods=["POST"])
    def login():
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            senha = request.form.get("senha", "")

            administrador = models.Administrador.query.filter_by(
                usuario=usuario
            ).first()

            if (
                administrador
                and check_password_hash(administrador.senha_hash, senha)
            ):
                login_user(administrador)
                return redirect(url_for("painel"))

            return render_template(
                "login.html",
                erro="Usuário ou senha inválidos."
            ), 401

        return render_template("login.html")

    @app.route("/painel")
    @login_required
    def painel():
        pontos = models.PontoHistorico.query.order_by(
            models.PontoHistorico.id.desc()
        ).all()

        return render_template("painel.html", pontos=pontos)

    @app.route("/pontos/<int:ponto_id>/qrcode")
    @login_required
    def gerar_qrcode(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status != "ativo":
            flash("Publique o ponto histórico antes de gerar seu QR Code.", "warning")
            return redirect(url_for("painel"))

        link = url_for(
            "visualizar_ponto",
            ponto_id=ponto.id,
            _external=True
        )

        qr = qrcode.QRCode(
            version=None,
            error_correction=ERROR_CORRECT_H,
            box_size=16,
            border=4
        )

        qr.add_data(link)
        qr.make(fit=True)

        imagem_qr = qr.make_image(
            fill_color="black",
            back_color="white"
        ).convert("RGBA")

        caminho_logo = os.path.join(
            app.static_folder,
            "img",
            "logo-villa-removebg-preview.png"
        )

        logo = Image.open(caminho_logo).convert("RGBA")

        tamanho_logo = imagem_qr.width // 5
        logo.thumbnail((tamanho_logo, tamanho_logo), Image.Resampling.LANCZOS)

        margem_logo = 16
        fundo_logo = Image.new(
            "RGBA",
            (logo.width + margem_logo * 2, logo.height + margem_logo * 2),
            "white"
        )

        fundo_logo.alpha_composite(
            logo,
            (margem_logo, margem_logo)
        )

        posicao_logo = (
            (imagem_qr.width - fundo_logo.width) // 2,
            (imagem_qr.height - fundo_logo.height) // 2
        )

        imagem_qr.alpha_composite(fundo_logo, posicao_logo)
        largura_final = imagem_qr.width + 100
        altura_final = imagem_qr.height + 250

        imagem_final = Image.new(
            "RGB",
            (largura_final, altura_final),
            "white"
        )

        imagem_final.paste(
            imagem_qr.convert("RGB"),
            (50, 30)
        )

        desenho = ImageDraw.Draw(imagem_final)

        caminho_fonte = os.path.join(
            app.static_folder,
            "fonts",
            "Montserrat-SemiBold.ttf"
        )

        fonte = ImageFont.truetype(caminho_fonte, 38)

        nome_ponto = ponto.nome

        palavras = nome_ponto.split()
        linhas = []
        linha_atual = ""

        largura_maxima = largura_final - 80

        for palavra in palavras:
            tentativa = f"{linha_atual} {palavra}".strip()

            largura_tentativa = desenho.textbbox(
                (0, 0),
                tentativa,
                font=fonte
            )[2]

            if largura_tentativa <= largura_maxima:
                linha_atual = tentativa
            else:
                if linha_atual:
                    linhas.append(linha_atual)

                linha_atual = palavra

        if linha_atual:
            linhas.append(linha_atual)

        altura_linha = 52
        posicao_y = imagem_qr.height + 65

        for linha in linhas:
            caixa_texto = desenho.textbbox(
                (0, 0),
                linha,
                font=fonte
            )

            largura_texto = caixa_texto[2] - caixa_texto[0]

            posicao_x = (largura_final - largura_texto) // 2

            desenho.text(
                (posicao_x, posicao_y),
                linha,
                fill="#202020",
                font=fonte
            )

            posicao_y += altura_linha

        arquivo = BytesIO()
        imagem_final.save(arquivo, format="PNG", dpi=(300, 300))
        arquivo.seek(0)

        return send_file(
            arquivo,
            mimetype="image/png",
            as_attachment=True,
            download_name=f"qrcode-ponto-{ponto.id}.png"
        )

    @app.route("/pontos/novo", methods=["GET", "POST"])
    @login_required
    def cadastrar_ponto():
        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            endereco = request.form.get("endereco", "").strip()
            data_historica = request.form.get("data_historica", "").strip()
            autor = request.form.get("autor", "").strip()

            if not nome or not endereco:
                flash("Preencha o nome e o endereço do ponto histórico.", "erro")
                return render_template("cadastrar_ponto.html"), 400

            if len(nome) > 200:
                flash("O nome deve ter no máximo 200 caracteres.", "erro")
                return render_template("cadastrar_ponto.html"), 400

            if len(endereco) > 300:
                flash("O endereço deve ter no máximo 300 caracteres.", "erro")
                return render_template("cadastrar_ponto.html"), 400

            if len(data_historica) > 150:
                flash("A data histórica deve ter no máximo 150 caracteres.", "erro")
                return render_template("cadastrar_ponto.html"), 400

            if len(autor) > 200:
                flash("O autor deve ter no máximo 200 caracteres.", "erro")
                return render_template("cadastrar_ponto.html"), 400

            ponto = models.PontoHistorico(
                nome=nome,
                endereco=endereco,
                data_historica=data_historica or None,
                autor=autor or None,
                status="ativo"
            )

            db.session.add(ponto)
            db.session.commit()

            flash("Ponto histórico cadastrado com sucesso!", "sucesso")
            return redirect(url_for("painel"))

        return render_template("cadastrar_ponto.html")

    @app.route("/pontos/<int:ponto_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_ponto(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Não é possível editar um ponto excluído.", "erro")
            return redirect(url_for("painel"))

        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            endereco = request.form.get("endereco", "").strip()
            data_historica = request.form.get("data_historica", "").strip()
            autor = request.form.get("autor", "").strip()

            if not nome or not endereco:
                flash(
                    "Preencha o nome e o endereço do ponto histórico.",
                    "erro"
                )
                return render_template("editar_ponto.html", ponto=ponto), 400

            if len(nome) > 200:
                flash("O nome deve ter no máximo 200 caracteres.", "erro")
                return render_template("editar_ponto.html", ponto=ponto), 400

            if len(endereco) > 300:
                flash("O endereço deve ter no máximo 300 caracteres.", "erro")
                return render_template("editar_ponto.html", ponto=ponto), 400

            if len(data_historica) > 150:
                flash("A data histórica deve ter no máximo 150 caracteres.", "erro")
                return render_template("editar_ponto.html", ponto=ponto), 400

            if len(autor) > 200:
                flash("O autor deve ter no máximo 200 caracteres.", "erro")
                return render_template("editar_ponto.html", ponto=ponto), 400

            ponto.nome = nome
            ponto.endereco = endereco
            ponto.data_historica = data_historica or None
            ponto.autor = autor or None

            db.session.commit()

            flash("Ponto histórico atualizado com sucesso!", "sucesso")
            return redirect(url_for("painel"))

        return render_template("editar_ponto.html", ponto=ponto)

    @app.route(
        "/pontos/<int:ponto_id>/conteudos",
        methods=["GET", "POST"]
    )
    @login_required
    def gerenciar_conteudos(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Não é possível editar um ponto excluído.", "erro")
            return redirect(url_for("painel"))

        tipos_validos = [
            "titulo",
            "subtitulo",
            "texto",
            "entrevista",
            "curiosidade"
        ]

        if request.method == "POST":
            tipo = request.form.get("tipo", "")
            texto = request.form.get("texto", "").strip()

            if len(texto) > 20000:
                flash(
                    "O conteúdo deve ter no máximo 20.000 caracteres.",
                    "erro"
                )
                return redirect(
                    url_for("gerenciar_conteudos", ponto_id=ponto.id)
                )

            if tipo not in tipos_validos or not texto:
                flash("Selecione um tipo válido e preencha o conteúdo.", "erro")
                return redirect(
                    url_for("gerenciar_conteudos", ponto_id=ponto.id)
                )

            try:
                ordem = int(request.form.get("ordem", "0"))
            except ValueError:
                flash("A ordem deve ser um número inteiro.", "erro")
                return redirect(
                    url_for("gerenciar_conteudos", ponto_id=ponto.id)
                )

            if not 0 <= ordem <= 10000:
                flash("A ordem deve estar entre 0 e 10.000.", "erro")
                return redirect(
                    url_for("gerenciar_conteudos", ponto_id=ponto.id)
                )

            conteudo = models.Conteudo(
                ponto_id=ponto.id,
                tipo=tipo,
                texto=texto,
                ordem=ordem
            )

            db.session.add(conteudo)

            try:
                db.session.commit()
            except Exception:
                db.session.rollback()

                app.logger.exception(
                    "Erro ao salvar conteúdo do ponto histórico."
                )

                flash(
                    "Não foi possível salvar o conteúdo. Tente novamente.",
                    "erro"
                )

                return redirect(
                    url_for("gerenciar_conteudos", ponto_id=ponto.id)
                )

            flash("Conteúdo adicionado com sucesso!", "sucesso")

            flash("Conteúdo adicionado com sucesso!", "sucesso")
            return redirect(
                url_for("gerenciar_conteudos", ponto_id=ponto.id)
            )

        conteudos = models.Conteudo.query.filter_by(
            ponto_id=ponto.id
        ).order_by(
            models.Conteudo.ordem,
            models.Conteudo.id
        ).all()

        return render_template(
            "gerenciar_conteudos.html",
            ponto=ponto,
            conteudos=conteudos,
            tipos_validos=tipos_validos
        )


    @app.route(
        "/conteudos/<int:conteudo_id>/excluir",
        methods=["POST"]
    )
    @login_required
    def excluir_conteudo(conteudo_id):
        conteudo = db.get_or_404(models.Conteudo, conteudo_id)
        ponto_id = conteudo.ponto_id

        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("O ponto está excluído; não é possível alterar seu conteúdo.", "erro")
            return redirect(url_for("painel"))

        db.session.delete(conteudo)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()

            app.logger.exception(
                "Erro ao excluir bloco de conteúdo."
            )

            flash(
                "Não foi possível excluir o conteúdo. Tente novamente.",
                "erro"
            )

            return redirect(
                url_for("gerenciar_conteudos", ponto_id=ponto_id)
            )

        flash("Bloco de conteúdo excluído.", "sucesso")
        return redirect(
            url_for("gerenciar_conteudos", ponto_id=ponto_id)
        )

    @app.route("/pontos/<int:ponto_id>/excluir", methods=["POST"])
    @login_required
    def excluir_ponto(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Este ponto histórico já está excluído.", "erro")
            return redirect(url_for("painel"))

        ponto.status = "excluido"
        db.session.commit()

        flash("Ponto histórico excluído com sucesso.", "sucesso")
        return redirect(url_for("painel"))

    @app.route(
        "/pontos/<int:ponto_id>/restaurar",
        methods=["POST"]
    )
    @login_required
    def restaurar_ponto(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status != "excluido":
            flash("Este ponto não está excluído.", "erro")
            return redirect(url_for("painel"))

        novo_status = request.form.get("status", "")

        if novo_status not in {"ativo", "em_atualizacao"}:
            flash("Selecione um status válido para restaurar o ponto.", "erro")
            return redirect(url_for("painel"))

        ponto.status = novo_status
        db.session.commit()

        if novo_status == "ativo":
            flash("Ponto restaurado e publicado com sucesso!", "sucesso")
        else:
            flash("Ponto restaurado como em atualização.", "sucesso")

        return redirect(url_for("painel"))

    @app.route(
        "/pontos/<int:ponto_id>/excluir-permanentemente",
        methods=["POST"]
    )
    @login_required
    def excluir_ponto_permanentemente(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status != "excluido":
            flash(
                "Somente pontos excluídos podem ser removidos permanentemente.",
                "erro"
            )
            return redirect(url_for("painel"))

        caminhos = [
            midia.caminho_arquivo
            for midia in ponto.midias
            if midia.caminho_arquivo
        ]

        try:
            db.session.delete(ponto)
            db.session.commit()

        except Exception:
            db.session.rollback()
            app.logger.exception(
                "Erro ao excluir permanentemente o ponto histórico."
            )
            flash(
                "Ocorreu um erro ao excluir o ponto do banco de dados.",
                "erro"
            )
            return redirect(url_for("painel"))

        if caminhos:
            try:
                storage.excluir_arquivos(caminhos)

            except Exception:
                app.logger.exception(
                    "O ponto foi removido do banco, mas houve erro "
                    "ao excluir suas mídias do Supabase Storage."
                )
                flash(
                    "O ponto foi removido, mas não foi possível excluir "
                    "todos os arquivos do armazenamento.",
                    "erro"
                )
                return redirect(url_for("painel"))

        flash(
            "Ponto histórico excluído permanentemente com sucesso!",
            "sucesso"
        )

        return redirect(url_for("painel"))

    @app.route(
        "/pontos/<int:ponto_id>/publicar",
        methods=["POST"]
    )
    @login_required
    def publicar_ponto(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status != "em_atualizacao":
            flash("Este ponto não está em atualização.", "erro")
            return redirect(url_for("painel"))

        ponto.status = "ativo"
        db.session.commit()

        flash("Ponto histórico publicado com sucesso!", "sucesso")

        return redirect(url_for("painel"))

    @app.route(
        "/pontos/<int:ponto_id>/fontes",
        methods=["GET", "POST"]
    )
    @login_required
    def gerenciar_fontes(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Não é possível editar um ponto excluído.", "erro")
            return redirect(url_for("painel"))

        if request.method == "POST":
            referencia = request.form.get("referencia", "").strip()
            url_fonte = request.form.get("url", "").strip()

            if not referencia:
                flash("A referência bibliográfica é obrigatória.", "erro")
                return redirect(
                    url_for("gerenciar_fontes", ponto_id=ponto.id)
                )

            if len(referencia) > 10000 or len(url_fonte) > 1000:
                flash("Um dos campos ultrapassou o tamanho permitido.", "erro")
                return redirect(
                    url_for("gerenciar_fontes", ponto_id=ponto.id)
                )

            if url_fonte:
                try:
                    partes_url = urlparse(url_fonte)

                    url_valida = (
                        partes_url.scheme in ("http", "https")
                        and bool(partes_url.hostname)
                        and "." in partes_url.hostname
                        and " " not in url_fonte
                    )

                except ValueError:
                    url_valida = False

                if not url_valida:
                    flash("Informe um endereço de fonte válido (HTTP ou HTTPS).", "erro")
                    return redirect(
                        url_for("gerenciar_fontes", ponto_id=ponto.id)
                    )

            fonte = models.FonteBibliografica(
                ponto_id=ponto.id,
                referencia=referencia,
                url=url_fonte or None
            )

            db.session.add(fonte)
            db.session.commit()

            flash("Fonte bibliográfica cadastrada com sucesso!", "sucesso")
            return redirect(
                url_for("gerenciar_fontes", ponto_id=ponto.id)
            )

        fontes = models.FonteBibliografica.query.filter_by(
            ponto_id=ponto.id
        ).order_by(
            models.FonteBibliografica.id.desc()
        ).all()

        return render_template(
            "gerenciar_fontes.html",
            ponto=ponto,
            fontes=fontes
        )
    
    @app.route("/pontos/<int:ponto_id>/midias")
    @login_required
    def gerenciar_midias(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Este ponto histórico está excluído.", "erro")
            return redirect(url_for("painel"))

        midias = (
            models.Midia.query
            .filter_by(ponto_id=ponto.id)
            .order_by(models.Midia.ordem)
            .all()
        )

        for midia in midias:
            if midia.caminho_arquivo:
                midia.url_publica = obter_url_publica(midia.caminho_arquivo)
            else:
                midia.url_publica = None

        return render_template(
            "gerenciar_midias.html",
            ponto=ponto,
            midias=midias
        )

    @app.route(
    "/pontos/<int:ponto_id>/midias/registrar",
    methods=["POST"]
    )
    @login_required
    def registrar_midia(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            return {"erro": "Este ponto está excluído."}, 400

        dados = request.get_json(silent=True)

        if not isinstance(dados, dict):
            return {"erro": "Dados da mídia inválidos."}, 400

        caminho = dados.get("caminho")
        tipo = dados.get("tipo")
        legenda = dados.get("legenda", "")

        if not isinstance(caminho, str):
            return {"erro": "Caminho de arquivo inválido."}, 400

        if not isinstance(tipo, str):
            return {"erro": "Tipo de mídia inválido."}, 400

        if not isinstance(legenda, str):
            return {"erro": "Legenda inválida."}, 400

        caminho = caminho.strip()
        tipo = tipo.strip()
        legenda = legenda.strip()

        if tipo not in {"imagem", "video", "audio"}:
            return {"erro": "Tipo de mídia inválido."}, 400

        prefixo_esperado = f"pontos/{ponto.id}/"

        if not caminho.startswith(prefixo_esperado):
            return {"erro": "Caminho de arquivo inválido."}, 400

        if len(caminho) > 1000 or not caminho[len(prefixo_esperado):]:
            return {"erro": "Caminho de arquivo inválido."}, 400

        if len(legenda) > 300:
            return {"erro": "A legenda deve ter no máximo 300 caracteres."}, 400

        upload_pendente = session.get("upload_pendente")

        if not upload_pendente:
            return {"erro": "Não existe um upload autorizado."}, 403

        if (
            upload_pendente["ponto_id"] != ponto.id
            or upload_pendente["caminho"] != caminho
            or upload_pendente["tipo"] != tipo
        ):
            return {"erro": "O arquivo não corresponde ao upload autorizado."}, 403

        nova_midia = models.Midia(
            ponto_id=ponto.id,
            tipo=tipo,
            caminho_arquivo=caminho,
            legenda=legenda or None,
            ordem=len(ponto.midias)
        )

        db.session.add(nova_midia)

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()

            try:
                storage.excluir_arquivos([caminho])
            except Exception:
                app.logger.exception(
                    "Não foi possível remover o arquivo após falha no registro da mídia."
                )

            return {"erro": "Não foi possível registrar a mídia. Tente novamente."}, 500

        session.pop("upload_pendente", None)

        return {
            "mensagem": "Mídia registrada com sucesso!",
            "id": nova_midia.id
        }, 201

    @app.route(
        "/pontos/<int:ponto_id>/midias/youtube",
        methods=["POST"]
    )
    @login_required
    def registrar_video_youtube(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("Este ponto está excluído.", "erro")
            return redirect(url_for("painel"))

        url_youtube = request.form.get("url_youtube", "").strip()
        legenda = request.form.get("legenda_youtube", "").strip()

        if not url_youtube:
            flash("Informe o link do vídeo do YouTube.", "erro")
            return redirect(
                url_for("gerenciar_midias", ponto_id=ponto.id)
            )

        if len(url_youtube) > 1000:
            flash("O link informado é muito longo.", "erro")
            return redirect(
                url_for("gerenciar_midias", ponto_id=ponto.id)
            )

        if len(legenda) > 300:
            flash("A legenda deve ter no máximo 300 caracteres.", "erro")
            return redirect(
                url_for("gerenciar_midias", ponto_id=ponto.id)
            )

        video_id = extrair_id_youtube(url_youtube)

        if not video_id:
            flash("O link informado não é um vídeo válido do YouTube.", "erro")
            return redirect(
                url_for("gerenciar_midias", ponto_id=ponto.id)
            )

        nova_midia = models.Midia(
            ponto_id=ponto.id,
            tipo="video",
            caminho_arquivo=None,
            url_externa=video_id,
            legenda=legenda or None,
            ordem=len(ponto.midias)
        )

        db.session.add(nova_midia)
        db.session.commit()

        flash("Vídeo do YouTube adicionado com sucesso!", "sucesso")

        return redirect(
            url_for("gerenciar_midias", ponto_id=ponto.id)
        )

    @app.route("/midias/<int:midia_id>/editar-legenda", methods=["POST"])
    @login_required
    def editar_legenda_midia(midia_id):
        midia = db.get_or_404(models.Midia, midia_id)
        ponto = midia.ponto

        if ponto.status == "excluido":
            return {"erro": "Este ponto está excluído."}, 400

        dados = request.get_json(silent=True) or {}
        legenda = dados.get("legenda", "")

        if not isinstance(legenda, str):
            return {"erro": "A legenda informada é inválida."}, 400

        legenda = legenda.strip()

        if len(legenda) > 300:
            return {
                "erro": "A legenda deve ter no máximo 300 caracteres."
            }, 400

        midia.legenda = legenda or None

        db.session.commit()

        return {
            "mensagem": "Legenda atualizada com sucesso!",
            "legenda": midia.legenda or ""
        }, 200

    @app.route("/midias/<int:midia_id>/alterar-ordem", methods=["POST"])
    @login_required
    def alterar_ordem_midia(midia_id):
        midia = db.get_or_404(models.Midia, midia_id)
        ponto = midia.ponto

        if ponto.status == "excluido":
            return {"erro": "Este ponto está excluído."}, 400

        dados = request.get_json(silent=True) or {}
        direcao = dados.get("direcao")

        if direcao not in {"cima", "baixo"}:
            return {"erro": "Direção inválida."}, 400

        midias = (
            models.Midia.query
            .filter_by(ponto_id=ponto.id)
            .order_by(models.Midia.ordem, models.Midia.id)
            .all()
        )

        indice_atual = next(
            i for i, item in enumerate(midias)
            if item.id == midia.id
        )

        if direcao == "cima":
            indice_vizinho = indice_atual - 1
        else:
            indice_vizinho = indice_atual + 1

        if indice_vizinho < 0 or indice_vizinho >= len(midias):
            return {
                "erro": "A mídia já está nessa posição."
            }, 400

        midias[indice_atual], midias[indice_vizinho] = (
            midias[indice_vizinho],
            midias[indice_atual]
        )

        for nova_ordem, item in enumerate(midias):
            item.ordem = nova_ordem

        db.session.commit()

        return {
            "mensagem": "Ordem das mídias atualizada com sucesso!",
            "ordem": midia.ordem
        }, 200

    @app.route("/midias/<int:midia_id>/excluir", methods=["POST"])
    @login_required
    def excluir_midia(midia_id):
        midia = db.get_or_404(models.Midia, midia_id)
        ponto = midia.ponto

        if ponto.status == "excluido":
            return {"erro": "Este ponto está excluído."}, 400

        caminho_arquivo = midia.caminho_arquivo

        db.session.delete(midia)

        midias_restantes = (
            models.Midia.query
            .filter_by(ponto_id=ponto.id)
            .order_by(models.Midia.ordem, models.Midia.id)
            .all()
        )

        for nova_ordem, item in enumerate(midias_restantes):
            item.ordem = nova_ordem

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            app.logger.exception(
                "Erro ao excluir o registro da mídia no banco de dados."
            )
            return {"erro": "Não foi possível excluir a mídia."}, 500

        if caminho_arquivo:
            try:
                storage.excluir_arquivos([caminho_arquivo])
            except Exception:
                app.logger.exception(
                    "A mídia foi removida do banco, mas não do armazenamento."
                )
                return {
                    "erro": "A mídia foi removida, mas não foi possível excluir o arquivo do armazenamento."
                }, 500

        return {
            "mensagem": "Mídia excluída com sucesso!"
        }, 200

    @app.route("/fontes/<int:fonte_id>/excluir", methods=["POST"])
    @login_required
    def excluir_fonte(fonte_id):
        fonte = db.get_or_404(models.FonteBibliografica, fonte_id)
        ponto_id = fonte.ponto_id

        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            flash("O ponto está excluído; não é possível alterar suas fontes.", "erro")
            return redirect(url_for("painel"))

        db.session.delete(fonte)
        db.session.commit()

        flash("Fonte bibliográfica excluída.", "sucesso")
        return redirect(
            url_for("gerenciar_fontes", ponto_id=ponto_id)
        )

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    @app.route("/pontos/<int:ponto_id>")
    def visualizar_ponto(ponto_id):
        ponto = db.session.get(models.PontoHistorico, ponto_id)

        if ponto is None:
            return render_template(
                "ponto_indisponivel.html",
                titulo="Ponto não encontrado",
                mensagem=(
                    "Este ponto histórico não existe  "
                    "em nosso sistema."
                )
            ), 404

        if ponto.status == "excluido":
            return render_template(
                "ponto_indisponivel.html",
                titulo="Página desativada",
                mensagem=(
                    "Esta página histórica foi desativada. "
                    "Agradecemos seu interesse pelo patrimônio de Amparo."
                )
            ), 410

        if ponto.status == "em_atualizacao":
            return render_template(
                "ponto_indisponivel.html",
                titulo="Página em atualização",
                mensagem=(
                    "Estamos atualizando as informações deste ponto histórico. "
                    "Por favor, volte em breve!"
                )
            ), 503
     
        if ponto.status != "ativo":
            return render_template(
                "ponto_indisponivel.html",
                titulo="Página indisponível",
                mensagem=(
                    "Esta página histórica está temporariamente indisponível."
                )
            ), 503

        midias_com_url = []

        for midia in sorted(
            ponto.midias,
            key=lambda midia: (midia.ordem, midia.id)
        ):
            midias_com_url.append({
                "id": midia.id,
                "tipo": midia.tipo,
                "legenda": midia.legenda,
                "ordem": midia.ordem,
                "url": (
                    obter_url_publica(midia.caminho_arquivo)
                    if midia.caminho_arquivo
                    else None
                ),
                "url_externa": midia.url_externa
            })

        return render_template(
            "ponto_publico.html",
            ponto=ponto,
            midias=midias_com_url
        )

    @app.route(
        "/pontos/<int:ponto_id>/midias/autorizacao",
        methods=["POST"]
    )
    @login_required
    def autorizar_upload_midia(ponto_id):
        ponto = db.get_or_404(models.PontoHistorico, ponto_id)

        if ponto.status == "excluido":
            return {"erro": "Este ponto está excluído."}, 400

        dados = request.get_json(silent=True) or {}

        nome_original = dados.get("nome")
        tipo_mime = dados.get("tipo")
        tamanho = dados.get("tamanho")

        if not isinstance(nome_original, str) or not isinstance(tipo_mime, str):
            return {"erro": "Dados do arquivo inválidos."}, 400

        nome_original = nome_original.strip()
        tipo_mime = tipo_mime.strip()

        if not nome_original or not tipo_mime:
            return {"erro": "Dados do arquivo incompletos."}, 400

        tipos_permitidos = {
            "image/jpeg": "imagem",
            "image/png": "imagem",
            "image/webp": "imagem",
            "image/gif": "imagem",
            "video/mp4": "video",
            "video/webm": "video",
            "audio/mpeg": "audio",
            "audio/wav": "audio",
            "audio/ogg": "audio",
            "audio/mp4": "audio",
        }

        extensoes_permitidas = {
            "image/jpeg": {".jpg", ".jpeg"},
            "image/png": {".png"},
            "image/webp": {".webp"},
            "image/gif": {".gif"},
            "video/mp4": {".mp4"},
            "video/webm": {".webm"},
            "audio/mpeg": {".mp3"},
            "audio/wav": {".wav"},
            "audio/ogg": {".ogg"},
            "audio/mp4": {".m4a"},
        }

        nome_seguro = secure_filename(nome_original)
        extensao = os.path.splitext(nome_seguro)[1].lower()

        if extensao not in extensoes_permitidas[tipo_mime]:
            return {"erro": "A extensão do arquivo não corresponde ao formato informado."}, 400

        if tipo_mime not in tipos_permitidos:
            return {"erro": "Formato de arquivo não permitido."}, 400

        if (
            not isinstance(tamanho, int)
            or isinstance(tamanho, bool)
            or tamanho <= 0
            or tamanho > 50 * 1024 * 1024
        ):
            return {"erro": "Arquivo inválido ou maior que 50 MB."}, 400

        if not nome_seguro:
            return {"erro": "Nome de arquivo inválido."}, 400

        caminho = (
            f"pontos/{ponto.id}/"
            f"{uuid.uuid4().hex}_{nome_seguro}"
        )

        try:
            resposta = gerar_url_upload(caminho)

            session["upload_pendente"] = {
                "ponto_id": ponto.id,
                "caminho": caminho,
                "tipo": tipos_permitidos[tipo_mime]
            }

            return {
                "caminho": caminho,
                "token": resposta["token"],
                "url": resposta["signed_url"],
                "tipo_midia": tipos_permitidos[tipo_mime],
                "tipo_mime": tipo_mime
            }

        except Exception:
            app.logger.exception("Erro ao gerar autorização de upload.")
            return {"erro": "Não foi possível autorizar o envio."}, 500

    return app