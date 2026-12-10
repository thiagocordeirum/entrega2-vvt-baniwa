"""Configuração da suíte: endereços do sistema sob teste.

Tudo que varia por ambiente entra aqui e pode ser sobrescrito por variável de
ambiente, para que a suíte rode contra produção, homologação ou um servidor
local sem alterar uma linha de teste.
"""

import os

#: Origem do sistema sob teste (SUT).
BASE_URL = os.environ.get("BAJA_BASE_URL", "https://bajauea.vercel.app").rstrip("/")

#: Projeto Firebase que serve de back-end. A chave de API web do Firebase é
#: pública por definição — ela viaja no pacote JavaScript entregue ao
#: navegador, e o controle de acesso real é feito pelas regras do Firestore,
#: não por segredo da chave. Extraída do pacote publicado do próprio sistema.
FIREBASE_API_KEY = os.environ.get(
    "BAJA_FIREBASE_API_KEY", "AIzaSyAXslcabBXMRVdv32SQ1hMO-srVUAX_194"
)
FIREBASE_PROJECT_ID = os.environ.get("BAJA_FIREBASE_PROJECT_ID", "site-baja-f6640")

IDENTITY_TOOLKIT = "https://identitytoolkit.googleapis.com/v1"
FIRESTORE = "https://firestore.googleapis.com/v1"

#: Tempo máximo de espera por uma condição na interface, em segundos.
ESPERA_UI = int(os.environ.get("BAJA_ESPERA_UI", "15"))
TIMEOUT_HTTP = int(os.environ.get("BAJA_TIMEOUT_HTTP", "30"))

#: Credenciais inexistentes, usadas só nos caminhos negativos de autenticação.
#: A suíte nunca usa credencial real: não há conta de teste fornecida pela
#: equipe (risco R1 registrado na Entrega 1).
EMAIL_INEXISTENTE = "nao.existe.vvt.baniwa@example.com"
SENHA_QUALQUER = "senha-que-nao-confere-123"


def url(caminho):
    """Monta a URL absoluta de um caminho do sistema."""
    return f"{BASE_URL}/{caminho.lstrip('/')}" if caminho != "/" else BASE_URL + "/"
