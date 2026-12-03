from app import db
from flask_login import UserMixin

class PontoHistorico(db.Model):
    __tablename__ = "ponto_historico"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    endereco = db.Column(db.String(300), nullable=False)
    data_historica = db.Column(db.String(150), nullable=True)
    autor = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="ativo")

    conteudos = db.relationship(
        "Conteudo",
        back_populates="ponto",
        cascade="all, delete-orphan"
    )

    midias = db.relationship(
        "Midia",
        back_populates="ponto",
        cascade="all, delete-orphan"
    )

    fontes = db.relationship(
        "FonteBibliografica",
        back_populates="ponto",
        cascade="all, delete-orphan"
    )

class Conteudo(db.Model):
    __tablename__ = "conteudo"

    id = db.Column(db.Integer, primary_key=True)
    ponto_id = db.Column(
        db.Integer,
        db.ForeignKey("ponto_historico.id"),
        nullable=False
    )
    tipo = db.Column(db.String(30), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    ordem = db.Column(db.Integer, nullable=False, default=0)

    ponto = db.relationship(
        "PontoHistorico",
        back_populates="conteudos"
    )

class Midia(db.Model):
    __tablename__ = "midia"

    id = db.Column(db.Integer, primary_key=True)
    ponto_id = db.Column(
        db.Integer,
        db.ForeignKey("ponto_historico.id"),
        nullable=False
    )
    
    tipo = db.Column(db.String(20), nullable=False)
    caminho_arquivo = db.Column(db.String(1000), nullable=True)
    url_externa = db.Column(db.String(100), nullable=True)
    legenda = db.Column(db.String(300), nullable=True)
    ordem = db.Column(db.Integer, nullable=False, default=0)

    ponto = db.relationship(
        "PontoHistorico",
        back_populates="midias"
    )

class FonteBibliografica(db.Model):
    __tablename__ = "fonte_bibliografica"

    id = db.Column(db.Integer, primary_key=True)
    ponto_id = db.Column(
        db.Integer,
        db.ForeignKey("ponto_historico.id"),
        nullable=False
    )
    referencia = db.Column(db.Text, nullable=False)
    url = db.Column(db.String(1000), nullable=True)

    ponto = db.relationship(
        "PontoHistorico",
        back_populates="fontes"
    )

class Administrador(UserMixin, db.Model):
    __tablename__ = "administrador"

    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(80), unique=True, nullable=False)
    senha_hash = db.Column(db.String(256), nullable=False)