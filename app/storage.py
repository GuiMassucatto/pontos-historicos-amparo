import os

from supabase import create_client

def obter_cliente_storage():
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "As credenciais do Supabase Storage não foram configuradas."
        )

    return create_client(supabase_url, supabase_key)

def gerar_url_upload(caminho_arquivo):
    cliente = obter_cliente_storage()

    resposta = cliente.storage.from_("midias-historicas").create_signed_upload_url(
        caminho_arquivo
    )

    return resposta

def obter_url_publica(caminho_arquivo):
    cliente = obter_cliente_storage()

    resposta = (
        cliente.storage
        .from_("midias-historicas")
        .get_public_url(caminho_arquivo)
    )

    return resposta

def excluir_arquivos(caminhos):
    if not caminhos:
        return

    cliente = obter_cliente_storage()

    resposta = (
        cliente.storage
        .from_("midias-historicas")
        .remove(caminhos)
    )

    if not resposta:
        raise RuntimeError("Não foi possível confirmar a exclusão dos arquivos.")

    return resposta