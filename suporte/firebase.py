"""Cliente fino do back-end Firebase do portal Baja UEA.

É a dependência externa da suíte: Identity Toolkit (autenticação) e Firestore
(dados). Está isolada neste módulo por dois motivos — os testes de API a
exercitam de verdade, e os testes de unidade a substituem por um dublê
(tests_unidade/test_firebase_com_mock.py), demonstrando o isolamento pedido
no item extra "Mocks ou stubs".
"""

from suporte import config, http_cliente

#: Resposta do provedor quando ele limita a taxa de tentativas. Não é defeito
#: do sistema sob teste: é condição do ambiente, e os testes de autenticação a
#: tratam pulando em vez de falhar (ver tests_api/test_auth_firebase.py).
LIMITE_DE_TAXA = "TOO_MANY_ATTEMPTS_TRY_LATER"

#: Códigos que o Identity Toolkit devolve para credencial que não confere.
#: São testados como conjunto, e não um a um, porque o Google já trocou
#: EMAIL_NOT_FOUND/INVALID_PASSWORD por INVALID_LOGIN_CREDENTIALS uma vez;
#: fixar uma única string tornaria o teste frágil a uma mudança do provedor.
ERROS_DE_CREDENCIAL = {
    "INVALID_LOGIN_CREDENTIALS",
    "INVALID_PASSWORD",
    "EMAIL_NOT_FOUND",
    "INVALID_EMAIL",
}


def url_autenticacao(operacao="accounts:signInWithPassword"):
    return f"{config.IDENTITY_TOOLKIT}/{operacao}?key={config.FIREBASE_API_KEY}"


def url_colecao(colecao):
    base = config.FIRESTORE
    projeto = config.FIREBASE_PROJECT_ID
    return f"{base}/projects/{projeto}/databases/(default)/documents/{colecao}"


def autenticar(email, senha):
    """Tenta autenticar. Devolve a `Resposta` crua, inclusive em 4xx."""
    return http_cliente.post(
        url_autenticacao(),
        {"email": email, "password": senha, "returnSecureToken": True},
    )


def ler_colecao(colecao):
    """Lê uma coleção do Firestore sem token. Devolve a `Resposta` crua."""
    return http_cliente.get(url_colecao(colecao))


def limitado_por_taxa(resposta):
    """True se o provedor recusou por excesso de tentativas, não por credencial."""
    return LIMITE_DE_TAXA in resposta.corpo


def codigo_de_erro(resposta):
    """Extrai `error.message` de uma resposta de erro do Firebase."""
    corpo = resposta.json()
    erro = corpo.get("error")
    if not isinstance(erro, dict):
        return None
    return erro.get("message")


def status_do_erro(resposta):
    """Extrai `error.status` (ex.: PERMISSION_DENIED) quando existir."""
    corpo = resposta.json()
    erro = corpo.get("error")
    if not isinstance(erro, dict):
        return None
    return erro.get("status")
