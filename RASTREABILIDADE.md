# Matriz de rastreabilidade — teste automatizado → caso manual / requisito

Equipe **Baniwa** · Entrega Única · Sistema sob teste: <https://bajauea.vercel.app>

Cada teste automatizado desta entrega liga-se ao caso de teste manual da
Entrega 1 que ele implementa. Quando o caso é novo — porque a automação
alcança o que o teste manual pela interface não alcançava — a coluna aponta
o requisito de origem e o identificador recebe o prefixo `CT-N` (novo).

Os requisitos (RF-01 a RF-11, RNF-01 a RNF-04) e os casos (CT-001 a CT-030)
são os do relatório da Entrega 1, `entrega1/Entrega1_Baniwa_PlanoDeTestes_BajaUEA.pdf`.

---

## Suíte de interface (UI) — Selenium

### Fluxo crítico 1 · Autenticação de membro

| Teste automatizado | Caso manual | Requisito |
|---|---|---|
| `test_pagina_de_login_apresenta_o_formulario` | CT-018 (pré-condição) | RF-08 |
| `test_login_com_campos_vazios_e_bloqueado_no_cliente` | CT-018 | RF-08 |
| `test_login_com_senha_incorreta_mostra_falha_e_nao_concede_acesso` | CT-019 | RF-08, RNF-02 |
| `test_mensagem_de_erro_nao_revela_se_a_conta_existe` | CT-020 | RNF-04 |
| `test_email_em_formato_invalido_e_barrado_antes_do_envio` | CT-019 (classe CE3) | RF-08 |
| `test_senha_abaixo_do_minimo_nao_concede_acesso` | CT-021 | RF-08 |
| `test_login_nao_deixa_sessao_aberta_apos_tentativa_falha` | CT-019 + CT-023 | RF-08, RF-09 |

> CT-022 (login bem-sucedido e redirecionamento por papel) **continua sem
> automação**, pelo mesmo motivo da Entrega 1: a equipe não forneceu conta de
> teste (risco R1). A suíte não tenta adivinhar senha de conta real.

### Fluxo crítico 2 · Controle de acesso à área restrita

| Teste automatizado | Caso manual | Requisito |
|---|---|---|
| `test_rota_de_gestao_redireciona_visitante_sem_sessao[/admin]` | CT-023 | RF-09 |
| `test_rota_de_gestao_redireciona_visitante_sem_sessao[/admin/horarios-equipe]` | CT-024 | RF-09 |
| `test_rota_de_gestao_redireciona_visitante_sem_sessao[/admin/processo-seletivo]` | CT-025 | RF-09 |
| `test_rota_operacional_tambem_deveria_redirecionar[/admin/eventos]` | CT-026 | RF-09 |
| `test_rota_operacional_tambem_deveria_redirecionar[/admin/perfil]` | CT-028 | RF-09 |
| `test_rota_operacional_tambem_deveria_redirecionar[/admin/meus-horarios]` | CT-027 | RF-09 |
| `test_evidencia_do_def_001_tela_interna_aparece_sem_sessao[...]` (3 rotas) | CT-026, CT-027, CT-028 | RF-09, RNF-03 |
| `test_evidencia_do_def_002_tela_fica_presa_em_carregamento[...]` (2 rotas) | CT-027, CT-028 | RNF-02 |
| `test_regras_do_firestore_negam_os_dados_mesmo_com_a_tela_aberta` | CT-026 | RNF-03 |
| `test_sair_do_sistema_nao_aparece_para_quem_nao_tem_sessao` | CT-023 | RF-09 |

### Fluxo crítico 3 · Contato e captação de patrocínio

| Teste automatizado | Caso manual | Requisito |
|---|---|---|
| `test_formulario_de_contato_apresenta_os_quatro_campos` | CT-012 (pré-condição) | RF-07 |
| `test_envio_com_todos_os_campos_vazios_e_bloqueado` | CT-012 | RF-07 |
| `test_email_em_formato_invalido_e_recusado[teste]` | CT-013 (CE3) | RF-07, RNF-02 |
| `test_email_em_formato_invalido_e_recusado[teste@]` | CT-013 (CE4) | RF-07, RNF-02 |
| `test_email_em_formato_invalido_e_recusado[teste@@teste.com]` | CT-013 (CE5) | RF-07, RNF-02 |
| `test_email_sem_dominio_de_topo_deveria_ser_recusado` | CT-014 (CE6) | RF-07 |
| `test_campos_so_com_espacos_deveriam_ser_recusados` | CT-015 (CE7) | RF-07 |
| `test_evidencia_dos_def_004_e_def_005_o_sistema_aceita_entrada_invalida` | CT-014 + CT-015 | RF-07 |
| `test_formulario_com_dados_validos_fica_pronto_para_envio` | CT-016 (parte automatizável) | RF-07 |
| `test_evidencia_do_def_007_botao_de_envio_sem_estado_de_processamento` | CT-017 | RNF-02 |

> CT-016 não é automatizado até o clique: concluir o envio dispara e-mail real
> para a caixa da equipe por uma API externa (risco R2 da Entrega 1). O teste
> cobre tudo até a fronteira da validação.

---

## Suíte de API — pytest

As sete operações exigidas (mínimo de cinco), com verificação de **status**,
**corpo da resposta** e **cenários de erro**.

| # | Operação | Teste automatizado | Caso manual | Requisito |
|---|---|---|---|---|
| 1 | `GET /` | `test_get_raiz_responde_200_com_html`, `test_get_raiz_entrega_o_documento_da_aplicacao` | CT-001 | RF-01 |
| 2 | `GET /assets/index-*.js` | `test_get_pacote_javascript_responde_200`, `test_pacote_javascript_e_servido_com_cache_imutavel` | CT-N01 (novo) | RF-01 |
| 3 | `GET /<rota-inexistente>` *(negativo)* | `test_rota_inexistente_é_devolvida_pela_origem_sem_404` | CT-004 | RF-11 |
| 3b | `GET /admin/eventos` *(negativo)* | `test_rota_do_painel_tambem_e_devolvida_pela_origem` | CT-026 | RF-09 |
| 4 | `POST accounts:signInWithPassword` — credencial inválida *(negativo)* | `test_credencial_invalida_responde_400`, `test_credencial_invalida_traz_codigo_de_erro_conhecido`, `test_credencial_invalida_nao_devolve_token` | CT-019 | RF-08 |
| 4b | idem — duas contas inexistentes *(negativo)* | `test_erro_de_autenticacao_nao_revela_se_a_conta_existe` | CT-020 | RNF-04 |
| 5 | `POST accounts:signInWithPassword` — e-mail malformado *(negativo)* | `test_email_malformado_responde_400_com_erro_de_email`, `test_resposta_de_erro_e_json_com_estrutura_do_firebase` | CT-019 | RF-08 |
| 6 | `GET /documents/eventos` *(negativo)* | `test_colecao_eventos_nega_leitura_anonima`, `test_negacao_nao_traz_documentos_no_corpo` | CT-026 | RNF-03 |
| 7 | `GET /documents/users` *(negativo)* | `test_colecao_users_deveria_negar_leitura_anonima`, `test_evidencia_do_def_009_*` (3 testes) | **CT-N02 (novo)** | RNF-03 |

> A operação 7 é o caso novo mais importante da entrega: foi ela que revelou o
> **DEF-009**. Veja `RELATORIO_QUALIDADE.md`.

---

## Suíte de unidade — pytest *(item extra)*

| Módulo de teste | Módulo coberto | Requisito codificado |
|---|---|---|
| `tests_unidade/test_rotas.py` (27 testes) | `suporte/rotas.py` | RF-09 — mapa de rotas e regra de sessão |
| `tests_unidade/test_validacao.py` (25 testes) | `suporte/validacao.py` | RF-07 — oráculo executável da validação |
| `tests_unidade/test_firebase_com_mock.py` (11 testes) | `suporte/firebase.py` | RF-08, RNF-03 — contrato do back-end |

---

## Cobertura dos requisitos da Entrega 1

| Requisito | Automatizado? | Onde |
|---|---|---|
| RF-01 navegação e rotas | sim | API operações 1 e 2 |
| RF-02 indicadores da home | não | conteúdo estático; CT-002 e CT-003 seguem manuais |
| RF-03 listagem de membros | não | idem |
| RF-04 acordeão de áreas | não | CT-005 a CT-008 seguem manuais |
| RF-05 galeria filtrável | não | CT-009 a CT-011 seguem manuais |
| RF-06 processo seletivo | não | CT-029 segue manual |
| RF-07 formulário de contato | **sim** | UI fluxo 3, unidade |
| RF-08 autenticação | **sim** | UI fluxo 1, API operações 4 e 5 |
| RF-09 controle de acesso | **sim** | UI fluxo 2, API operação 3b, unidade |
| RF-10 painel do membro | **sim** | UI fluxo 2 |
| RF-11 página 404 | **sim** | API operação 3 |
| RNF-01 responsividade | não | CT-030 segue manual |
| RNF-02 retorno visual | **sim** | UI fluxos 1 e 3 |
| RNF-03 proteção dos dados | **sim** | API operações 6 e 7 |
| RNF-04 erro que não revela contas | **sim** | UI fluxo 1, API operação 4b |

Nove dos quinze requisitos passam a ter verificação automatizada. Os seis
restantes são de conteúdo estático ou de componentes de interface sem risco
associado, e seguem cobertos pelos casos manuais da Entrega 1 — automatizá-los
custaria mais do que o risco que mitigam.
