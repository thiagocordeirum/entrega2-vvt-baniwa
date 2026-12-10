"""Mapa de rotas do portal Baja UEA e a regra de acesso do RF-09.

Este módulo é a fonte única da verdade sobre quais rotas existem e quais
exigem sessão autenticada. A suíte de UI (tests_ui/test_fluxo_controle_acesso.py)
parametriza os testes a partir daqui, para que a regra não fique repetida
em cada teste.

Origem dos dados: Tabela 1 (rotas do sistema sob teste) e requisito RF-09 do
relatório da Entrega 1.
"""

PUBLICA = "publica"
PROTEGIDA_POR_PAPEL = "protegida_por_papel"
OPERACIONAL = "operacional"
INEXISTENTE = "inexistente"

PREFIXO_PAINEL = "/admin"

#: Site institucional, aberto a qualquer visitante.
ROTAS_PUBLICAS = (
    "/",
    "/equipe",
    "/subsistemas",
    "/historico",
    "/processo-seletivo",
    "/contato",
    "/login",
)

#: Telas de gestão: no código publicado estão sob o componente de guarda de papel.
ROTAS_PROTEGIDAS_POR_PAPEL = (
    "/admin",
    "/admin/horarios-equipe",
    "/admin/processo-seletivo",
)

#: Telas operacionais do membro: no código publicado são filhas diretas do
#: layout do painel, fora da guarda. É exatamente essa omissão que o DEF-001
#: da Entrega 1 reporta — mas a regra RF-09 vale para as seis igualmente.
ROTAS_OPERACIONAIS = (
    "/admin/eventos",
    "/admin/perfil",
    "/admin/meus-horarios",
)


#: Tabela única rota -> categoria. Deriva das tuplas acima para que uma rota
#: nova precise ser declarada em um lugar só.
MAPA = {
    **{rota: PUBLICA for rota in ROTAS_PUBLICAS},
    **{rota: PROTEGIDA_POR_PAPEL for rota in ROTAS_PROTEGIDAS_POR_PAPEL},
    **{rota: OPERACIONAL for rota in ROTAS_OPERACIONAIS},
}


def classificar(rota):
    """Devolve a categoria de uma rota: pública, do painel ou inexistente."""
    return MAPA.get(rota, INEXISTENTE)


def exige_sessao(rota):
    """RF-09: toda rota sob /admin exige sessão autenticada, sem exceção."""
    return rota == PREFIXO_PAINEL or rota.startswith(PREFIXO_PAINEL + "/")


def rotas_do_painel():
    """As seis rotas da área restrita, na ordem em que a Entrega 1 as lista."""
    return [rota for rota in MAPA if exige_sessao(rota)]


def destino_esperado_sem_sessao(rota):
    """Onde um visitante sem sessão deveria terminar ao pedir `rota`."""
    return "/login" if exige_sessao(rota) else rota
