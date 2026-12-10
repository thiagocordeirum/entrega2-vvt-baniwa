"""Fixtures compartilhadas pelas três suítes.

Cada teste de UI recebe um navegador novo, sem estado herdado do teste
anterior — é o que torna os testes independentes entre si, critério explícito
do enunciado.
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from suporte import config


def pytest_addoption(parser):
    parser.addoption(
        "--mostrar-navegador",
        action="store_true",
        default=False,
        help="Roda a suíte de UI com o Chrome visível, em vez de headless.",
    )


@pytest.fixture(scope="session")
def base_url():
    """Origem do sistema sob teste."""
    return config.BASE_URL


@pytest.fixture
def navegador(request):
    """Um Chrome por teste, descartado ao fim — sem estado compartilhado."""
    opcoes = Options()
    if not request.config.getoption("--mostrar-navegador"):
        opcoes.add_argument("--headless=new")
    for argumento in (
        "--no-sandbox",
        "--disable-gpu",
        "--disable-dev-shm-usage",
        "--window-size=1280,800",
        "--lang=pt-BR",
    ):
        opcoes.add_argument(argumento)

    driver = webdriver.Chrome(options=opcoes)
    driver.set_page_load_timeout(config.TIMEOUT_HTTP)
    yield driver
    driver.quit()
