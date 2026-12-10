# Testes funcionais automatizados — Portal Baja UEA

[![testes](https://github.com/thiagocordeirum/entrega2-vvt-baniwa/actions/workflows/testes.yml/badge.svg)](https://github.com/thiagocordeirum/entrega2-vvt-baniwa/actions/workflows/testes.yml)

**Equipe Baniwa** · Entrega Única (2+3) · Tópicos Especiais em Computação II —
Verificação, Validação e Testes (ESTCMP069) · Turma ECP08_T01 · 2026/02
Professor: Jonathas Silva dos Santos

| | |
|---|---|
| Sistema sob teste | <https://bajauea.vercel.app> — portal institucional e área restrita da Equipe Baja UEA |
| Mesmo sistema da | Entrega 1 (plano de testes e 30 casos manuais) |
| Integrantes | Cristiano Peniche Ceccon · João Victor Mattos Lopes · Thiago Cordeiro de Melo |

Suíte de testes funcionais automatizados cobrindo **3 fluxos críticos de
interface** (Selenium) e **7 operações de API** (pytest), rastreados aos casos
de teste manuais da Entrega 1.

---

## Pré-requisitos

| Requisito | Versão | Observação |
|---|---|---|
| Python | 3.10 ou superior | testado em 3.12.3 |
| Google Chrome | 120 ou superior | testado em 158; o Selenium Manager baixa o chromedriver sozinho |
| Acesso à internet | — | as suítes de UI e de API rodam contra o sistema em produção |

A suíte de **unidade** não precisa de navegador nem de rede.

## Instalação

```bash
git clone <url-deste-repositorio>
cd entrega2
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Como executar

| O que | Comando | Tempo |
|---|---|---|
| **Tudo** | `pytest` | ~3 min |
| Só a suíte de interface | `pytest tests_ui` | ~2 min 40 s |
| Só a suíte de API | `pytest tests_api` | ~9 s |
| Só a suíte de unidade (sem rede) | `pytest tests_unidade` | ~0,2 s |
| Só os cenários negativos | `pytest -m negativo` | ~1 min |
| Só os testes que documentam defeitos | `pytest -m defeito` | ~1 min |
| Com o navegador visível | `pytest tests_ui --mostrar-navegador` | ~3 min |

### Gerando a evidência de execução

```bash
pytest --junitxml=evidencias/resultado-junit.xml          # JUnit XML
pytest --html=evidencias/relatorio.html --self-contained-html   # relatório HTML
```

### Apontando para outro ambiente

Nenhum endereço está fixo no código dos testes:

```bash
BAJA_BASE_URL=https://homologacao.exemplo.app pytest tests_ui
```

Outras variáveis: `BAJA_FIREBASE_API_KEY`, `BAJA_FIREBASE_PROJECT_ID`,
`BAJA_ESPERA_UI` (segundos), `BAJA_TIMEOUT_HTTP` (segundos).

---

## O que é coberto

### 3 fluxos críticos de interface — `tests_ui/`

| Fluxo | Arquivo | Por que é crítico |
|---|---|---|
| **Autenticação de membro** | `test_fluxo_autenticacao.py` | porta de entrada única da área interna (RF-08) |
| **Controle de acesso à área restrita** | `test_fluxo_controle_acesso.py` | separa o site público dos dados internos da equipe (RF-09, RF-10) |
| **Contato e captação de patrocínio** | `test_fluxo_contato.py` | canal de conversão de patrocinador e candidato (RF-07) |

O sistema não tem cadastro nem compra; estes são os três fluxos de maior
risco, conforme a tabela de itens a testar da Entrega 1.

### 7 operações de API — `tests_api/`

| # | Operação | Verifica |
|---|---|---|
| 1 | `GET /` | status, `content-type`, corpo |
| 2 | `GET /assets/index-*.js` | status, tipo, tamanho, política de cache |
| 3 | `GET /<rota-inexistente>` | status e corpo — **cenário de erro** |
| 4 | `POST accounts:signInWithPassword` (credencial inválida) | status 400, código de erro, ausência de token — **cenário de erro** |
| 5 | `POST accounts:signInWithPassword` (e-mail malformado) | status, estrutura do corpo de erro — **cenário de erro** |
| 6 | `GET /documents/eventos` | negação de leitura anônima — **cenário de erro** |
| 7 | `GET /documents/users` | negação de leitura anônima — **cenário de erro** |

### Como os defeitos aparecem na suíte

Seis testes estão marcados com `xfail(strict=True)`: afirmam a regra correta
do requisito e falham porque o sistema está em desacordo com ela. Não são
testes errados — documentam defeitos abertos. Se a equipe corrigir o sistema,
o teste reporta `XPASS` e **a suíte passa a falhar**, avisando que o marcador
deve ser removido. Assim a suíte fica verde sem esconder defeito.

Para cada um deles há um teste "evidência" que passa e registra o
comportamento observado, de modo que o relatório de execução mostre o defeito.

---

## Relatório técnico

> **Há um único relatório neste repositório.** É o PDF abaixo, em `relatorio/`.
> `RELATORIO_QUALIDADE.md` é outro artefato: o relatório de qualidade do item
> extra, em Markdown, com as métricas e o relato dos defeitos.

O relatório completo da entrega, em PDF, está em
**[`relatorio/EntregaUnica_Baniwa_TestesAutomatizados_BajaUEA.pdf`](relatorio/EntregaUnica_Baniwa_TestesAutomatizados_BajaUEA.pdf)**
(25 páginas): fundamentação, arquitetura da suíte, rastreabilidade, resultados
de execução, o relatório do defeito DEF-009 e a análise crítica. A fonte LaTeX
está em `relatorio/relatorio.tex`; recompile com `relatorio/compilar.sh`.

## Rastreabilidade

A matriz completa está em **[`RASTREABILIDADE.md`](RASTREABILIDADE.md)**: cada
teste automatizado ligado ao caso manual da Entrega 1 que implementa, ou ao
requisito quando o caso é novo.

## Evidência de execução

Em **[`evidencias/`](evidencias/)**:

| Arquivo | O que é |
|---|---|
| `resultado-junit.xml` | relatório JUnit XML da execução completa — 131 testes, 0 falhas, 0 erros |
| `execucao-completa.log` | log detalhado, teste a teste, com o resultado de cada um |
| `cobertura.txt` | relatório de cobertura dos módulos de suporte |
| `cobertura/` | arquivos de cobertura linha a linha, por módulo |

---

## Estrutura

```
entrega2/
├── suporte/              módulos de apoio (alvo dos testes de unidade)
│   ├── config.py         endereços e tempos, todos sobrescritíveis por ambiente
│   ├── rotas.py          mapa de rotas e a regra de acesso do RF-09
│   ├── validacao.py      oráculo executável da validação do RF-07
│   ├── firebase.py       cliente do back-end (dependência isolada por mock)
│   └── http_cliente.py   cliente HTTP da suíte de API
├── tests_ui/             3 fluxos críticos (Selenium)
│   └── paginas/          Page Objects — seletores num lugar só
├── tests_api/            7 operações de API (pytest)
├── tests_unidade/        testes de unidade dos módulos de suporte
├── evidencias/           relatórios de execução
└── .github/workflows/    pipeline de CI
```

---

## Extras

Itens extras entregues, com a evidência de cada um:

| Item extra | Onde está | Evidência |
|---|---|---|
| **Testes de unidade** | `tests_unidade/` | 83 testes cobrindo **4 módulos**: `suporte/rotas.py`, `suporte/validacao.py`, `suporte/firebase.py` e `suporte/http_cliente.py` |
| **TDD** | histórico de commits | ciclo red-green-refactor completo em **2 funcionalidades** — ver abaixo |
| **Cobertura de código** | [`evidencias/cobertura.txt`](evidencias/cobertura.txt) | **90% de comandos e de ramos**, medido com `coverage.py` no pipeline de CI (`Required test coverage of 70% reached. Total coverage: 90.00%`). `rotas.py`, `validacao.py` e `firebase.py` em **100%**. O portão `--cov-fail-under=70` passa a cada push |
| **Mocks ou stubs** | `tests_unidade/test_firebase_com_mock.py` | a **rede** (Identity Toolkit e Firestore) é isolada com `unittest.mock.patch`; 11 testes rodam sem conexão e exercitam caminhos caros de provocar, como um 503 do provedor |
| **Pipeline de CI/CD** | [`.github/workflows/testes.yml`](.github/workflows/testes.yml) · [execução](https://github.com/thiagocordeirum/entrega2-vvt-baniwa/actions) | dois jobs (unidade+API, interface) a cada push e pull request. **Ambos verdes** no runner limpo, o que também prova que as instruções de instalação deste README funcionam do zero. Badge de status no topo |
| **Mutation testing** | [`evidencias/mutacao.txt`](evidencias/mutacao.txt), ferramenta em [`tools/mutacao.py`](tools/mutacao.py) | **11 de 11 mutantes mortos (100%)**. A primeira execução matou 8 de 11; os 3 sobreviventes apontaram lacunas reais, que foram fechadas com novos testes — ver abaixo |
| **Relatório de qualidade** | [`RELATORIO_QUALIDADE.md`](RELATORIO_QUALIDADE.md) | métricas consolidadas, os 9 defeitos com status, o relatório completo do **DEF-009** (novo) e análise crítica |

### Evidência de TDD

Duas funcionalidades construídas com o ciclo completo, verificável em
`git log --oneline`:

| Funcionalidade | RED | GREEN | REFACTOR |
|---|---|---|---|
| `suporte/rotas.py` — mapa de rotas do RF-09 | `test(rotas): RED — mapa de rotas do RF-09 ainda nao existe` | `feat(rotas): GREEN — implementa o mapa de rotas e a regra do RF-09` | `refactor(rotas): tabela unica rota->categoria, sem mudar comportamento` |
| `suporte/validacao.py` — oráculo do RF-07 | `test(validacao): RED — oraculo executavel do RF-07 ainda nao existe` | `feat(validacao): GREEN — implementa o oraculo executavel do RF-07` | — |

Cada commit RED foi feito com os testes falhando de verdade (`ImportError`: o
módulo ainda não existia); a mensagem registra a falha observada.

### Mutation testing: o que ele encontrou

Cobertura diz quais linhas executaram; mutação diz se a suíte **percebe** quando
elas mudam de comportamento. A ferramenta (`tools/mutacao.py`) aplica onze
alterações pequenas e plausíveis aos módulos de suporte, uma de cada vez, numa
cópia temporária do projeto, e roda a suíte de unidade contra cada uma.

A primeira execução matou **8 de 11**. Os três sobreviventes eram lacunas reais:

| Mutante que sobreviveu | Lacuna que ele expôs | Teste acrescentado |
|---|---|---|
| prefixo do painel perde a barra final | nenhum teste usava rota como `/administrativo`, que começa com `/admin` sem pertencer ao painel | `test_rota_que_apenas_comeca_com_admin_nao_pertence_ao_painel` |
| e-mail deixa de ser aparado antes de validar | nenhum teste usava endereço válido com espaço nas bordas | `test_aceita_email_valido_com_espaco_nas_bordas` |
| domínio de topo passa a aceitar uma letra só | nenhum teste usava `a@b.c` | caso acrescentado à parametrização de classes inválidas |

Depois de fechadas as três lacunas: **11 de 11 mortos (100%)**, com a suíte de
unidade passando de 63 para 83 testes. O ganho não foi o número — foi
descobrir que três comportamentos que eu achava verificados não estavam.

```bash
python tools/mutacao.py --relatorio evidencias/mutacao.txt
```

### Resultado que mais importa

A suíte de API encontrou um defeito **crítico e novo**, que a Entrega 1 não
tinha achado: a coleção `users` do Firestore é legível sem autenticação e
expõe nome, e-mail e data de nascimento dos 36 membros da equipe (**DEF-009**).
O relatório completo está em [`RELATORIO_QUALIDADE.md`](RELATORIO_QUALIDADE.md).

---

## Notas de responsabilidade

* A suíte **nunca conclui o envio** do formulário de contato: isso dispararia
  e-mail real para a caixa da equipe (risco R2 da Entrega 1). Os testes param
  na fronteira da validação.
* A suíte **não usa credencial real** e não tenta adivinhar senha. Os caminhos
  negativos de autenticação usam endereços reconhecidamente inexistentes no
  domínio reservado `example.com`.
* Os testes do DEF-009 asseveram **contagem de documentos e nomes de campo**;
  nenhum valor de dado pessoal é impresso, para que o relatório de execução
  não se torne ele próprio um vazamento.
* A chave de API do Firebase em `suporte/config.py` é pública por construção —
  ela é entregue ao navegador de qualquer visitante dentro do pacote
  JavaScript. O controle de acesso real é feito pelas regras do Firestore, e é
  exatamente a falha dessas regras que o DEF-009 reporta.
