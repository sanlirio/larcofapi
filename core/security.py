from passlib.context import CryptContext

CRIPTO = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verificar_senha(senha: str, senha_hash: str) -> bool:
    """
    Função para verificar se a senha esta correta comparando a senha em texto puro,
    informada pelo usuario, eo hash da senha que estará salvo no banco de dados durante a criação
    da conta do usuario.
    """
    return CRIPTO.verify(senha, senha_hash)

def gerar_hash_senha(senha: str):
     # Evita erro de senhas longas (> 72 bytes)
    senha_bytes = senha.encode("utf-8")
    if len(senha_bytes) > 72:
        senha_bytes = senha_bytes[:72]
        senha = senha_bytes.decode("utf-8", errors="ignore")
    """
    Função para gerar o hash da senha informada pelo usuario.
    """
    return CRIPTO.hash(senha)