# Relatório de qualidade — Entrega Única

Equipe **Baniwa** · Tópicos Especiais em Computação II (ESTCMP069) · 2026/02
Sistema sob teste: portal da Equipe Baja UEA — <https://bajauea.vercel.app>
Pacote verificado: `index-B3jeKXNN.js`

---

## 1. Métricas consolidadas

| Suíte | Testes | Passou | `xfail` (defeito aberto) | Tempo |
|---|---|---|---|---|
| Interface (Selenium) | 30 | 25 | 5 | ~2 min 36 s |
| API (pytest) | 18 | 17 | 1 | ~10 s |
| Unidade (pytest, sem rede) | 83 | 83 | 0 | ~0,2 s |
| **Total** | **131** | **125** | **6** | **~2 min 36 s** |

| Cobertura exigida pelo enunciado | Exigido | Entregue |
|---|---|---|
| Fluxos críticos de UI | 3 | 3 |
| Endpoints / operações de API | 5 | 7 |
| Cenários de erro na API | 1 | 6 das 7 operações |

| Qualidade da própria suíte | — | Entregue |
|---|---|---|
| Cobertura dos módulos de suporte | 70% (meta do enunciado) | **90%** de comandos e de ramos, medido com `coverage.py` no CI |
| Mutantes mortos | — | **11 de 11 (100%)** |

Nove dos quinze requisitos da Entrega 1 passaram a ter verificação
automatizada (detalhe em `RASTREABILIDADE.md`).

---

## 2. Defeitos no projeto, com status

Oito defeitos vieram da Entrega 1. O nono foi encontrado **por esta suíte**.

| ID | Defeito | Severidade | Status | Verificado por |
|---|---|---|---|---|
| **DEF-009** | **Coleção `users` do Firestore legível sem autenticação** | **Crítica** | **Aberto — novo** | `tests_api/test_firestore.py` |
| DEF-001 | Telas internas do painel exibidas sem autenticação | Crítica | Aberto | `tests_ui/test_fluxo_controle_acesso.py` |
| DEF-002 | Tela presa em "Carregando…" quando o acesso é negado | Alta | Aberto | `tests_ui/test_fluxo_controle_acesso.py` |
| DEF-003 | Rota inexistente cai na tela técnica do framework | Média | Aberto | `tests_api/test_origem_http.py` |
| DEF-004 | Contato aceita e-mail sem domínio de topo | Média | Aberto | `tests_ui/test_fluxo_contato.py` |
| DEF-005 | Contato aceita campos só com espaços | Média | Aberto | `tests_ui/test_fluxo_contato.py` |
| DEF-006 | Home informa 10 competições; histórico lista 11 | Baixa | Aberto | não automatizado (conteúdo estático) |
| DEF-007 | Botão de envio sem estado de processamento | Média | Aberto | `tests_ui/test_fluxo_contato.py` |
| DEF-008 | Botão "CADASTRAR MEU INTERESSE" sem ação | Média | Aberto | não automatizado |

Nenhum defeito da Entrega 1 foi corrigido: o pacote em produção é o mesmo
(`index-B3jeKXNN.js`) desde setembro.

---

## 3. DEF-009 — relatório do defeito novo

**Título:** a coleção `users` do Cloud Firestore permite leitura anônima e
expõe dados pessoais dos membros da equipe.

**Severidade:** crítica · **Prioridade:** máxima · **Status:** aberto
**Requisito violado:** RNF-03 — *dados restritos devem ser protegidos por
regras de segurança no servidor*
**Caso de teste:** CT-N02 (novo)

**Ambiente:** produção, API REST do Cloud Firestore, projeto `site-baja-f6640`,
sem token de autenticação.

**Passos para reproduzir**

1. Obter o identificador do projeto Firebase no pacote JavaScript público do
   portal (ele é entregue a qualquer visitante pelo navegador).
2. Emitir `GET` para a coleção `users` da API REST do Firestore desse projeto,
   **sem** cabeçalho de autorização.
3. Repetir para a coleção `eventos`.

**Resultado esperado:** as duas coleções respondem `403 PERMISSION_DENIED`,
como manda o RNF-03.

**Resultado obtido:** `eventos` responde `403 PERMISSION_DENIED` — correto.
`users` responde **`200 OK`** e devolve **36 documentos**, um por membro ativo
da equipe, cada um com os campos `name`, `email`, `birthDate`, `course`,
`nickname`, `bio`, `photoURL`, `role` e `area`.

**Evidência:** `tests_api/test_firestore.py`, testes
`test_evidencia_do_def_009_*`. As asserções usam **contagem de documentos e
nomes de campo** — nenhum valor é impresso, para que o relatório de execução
não se torne ele próprio um vazamento.

**Impacto.** Nome completo, e-mail e **data de nascimento** de 36 estudantes
ficam legíveis por qualquer pessoa na internet. Não é necessário burlar nada:
o identificador do projeto é público por construção, e a única barreira
prevista — as regras do Firestore — não foi aplicada a esta coleção. O
conjunto nome + e-mail + data de nascimento é material típico de tentativa de
fraude de identidade, e trata-se de dado pessoal de terceiros sob a LGPD. A
severidade é maior que a do DEF-001, que até aqui era o defeito mais grave do
projeto.

**Causa provável.** As regras de segurança do Firestore foram escritas por
coleção, e a de `users` ficou permissiva — provavelmente para que a página
pública `/equipe` conseguisse listar os membros sem exigir login. A página
precisa de `name`, `role` e `area`; a regra, porém, libera o documento
inteiro, inclusive `email` e `birthDate`.

**Correção sugerida**

1. *Imediato:* restringir a leitura de `users` a usuário autenticado.
2. *Para manter a página `/equipe` pública:* publicar uma coleção separada
   apenas com os campos de exibição (`name`, `role`, `area`, `photoURL`), e
   manter `email`, `birthDate` e `bio` em `users`, sob regra restrita.
3. Revisar as regras de **todas** as coleções, não só das duas conhecidas —
   esta suíte verifica as duas que o pacote referencia.

---

## 4. Análise crítica

**A automação encontrou o que o teste manual não tinha como encontrar.** Na
Entrega 1, o RNF-03 foi dado como *atendido*, e a conclusão escrita lá era que
o DEF-001 se limitava à interface porque "a camada de dados permaneceu
protegida". Essa conclusão **estava errada**, e vale entender por quê: o teste
manual observou a camada de dados **através do navegador**, e o navegador só
consultava a coleção que a tela aberta precisava — `eventos`. A coleção
`users` nunca era requisitada numa tela de visitante, então nunca apareceu.
A suíte de API consulta coleção por coleção, direto na fonte, e a
inconsistência saltou no primeiro teste parametrizado.

Isso é um argumento concreto a favor de testar abaixo da interface: não por
ser mais rápido — embora os testes de API rodem em 9 segundos contra 2 min 40
da UI —, mas porque **alcança superfície que a interface não exercita**.

**O custo de uma suíte que esconde defeito.** Seis testes desta entrega estão
marcados com `xfail(strict=True)`. A tentação seria ajustá-los até ficarem
verdes — escrever "a tela aparece" em vez de "a tela deveria redirecionar".
Seria o erro clássico de copiar o oráculo do código: a suíte ficaria verde e
cega. Com `strict=True`, se a equipe corrigir qualquer um dos defeitos o teste
reporta `XPASS` e **a suíte falha**, avisando que o marcador precisa sair. O
verde continua significando alguma coisa.

**Fragilidade.** Três decisões reduziram o acoplamento à implementação:
seletores estruturais (`[data-sidebar]`) em vez de texto, depois de descobrir
que o site aplica `text-transform: uppercase` e o DOM guarda `"Gestão de
Equipe"` enquanto a tela mostra `"GESTÃO DE EQUIPE"`; espera por condição
(`WebDriverWait`) em vez de `sleep`, inclusive para telas com mais de um
desfecho possível; e asserção sobre um **conjunto** de códigos de erro do
Firebase em vez de uma string fixa, já que o Google consolidou
`EMAIL_NOT_FOUND` e `INVALID_PASSWORD` em `INVALID_LOGIN_CREDENTIALS` sem
aviso. Nenhum `time.sleep` aparece na suíte.

**O que esta suíte ainda não cobre.** Os fluxos internos autenticados
continuam fora, por falta de conta de teste (risco R1 da Entrega 1): salvar
horários, editar perfil e cadastrar evento nunca foram exercitados, nem
manual nem automaticamente. O envio real do formulário de contato (CT-016)
também segue sem cobertura, porque concluir o envio dispara e-mail para a
caixa da equipe (risco R2). Os dois pontos cegos são os mesmos de setembro, e
só se resolvem com um ambiente de homologação e credenciais de teste.

**Conclusão.** A parte do sistema voltada ao público funciona. O problema
continua na fronteira entre o site e os dados internos — e agora sabe-se que
ela é mais permeável do que a Entrega 1 concluiu. O DEF-009 deve ser corrigido
antes de qualquer outro item desta lista, inclusive antes do DEF-001.
