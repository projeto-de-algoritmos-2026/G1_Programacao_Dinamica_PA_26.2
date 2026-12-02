import pytest

from alinhamento import alinhar, corrigir_endereco
from dados import gerar_cadastro, gerar_enderecos_digitados


def test_exemplo_do_slide():
    custo, (x_alinhado, y_alinhado) = alinhar("CTACCG", "TACATG")

    assert custo == 3
    assert len(x_alinhado) == len(y_alinhado)
    assert x_alinhado.replace("-", "") == "CTACCG"
    assert y_alinhado.replace("-", "") == "TACATG"


def test_strings_iguais_tem_custo_zero():
    assert alinhar("Quadra 5", "Quadra 5") == (0, ("Quadra 5", "Quadra 5"))


@pytest.mark.parametrize("x, y", [("", "abc"), ("abc", "")])
def test_string_vazia_custa_o_tamanho_da_outra(x, y):
    assert alinhar(x, y)[0] == 3


def test_corrige_endereco_abreviado():
    cadastro = ["Rua das Flores 25", "Quadra 5 Conjunto B"]
    assert corrigir_endereco("Qd 5 Cj B", cadastro)[0] == "Quadra 5 Conjunto B"


def test_corrige_os_enderecos_de_exemplo():
    cadastro = gerar_cadastro()
    for digitado, esperado in gerar_enderecos_digitados():
        assert corrigir_endereco(digitado, cadastro)[0] == esperado


def test_cadastro_vazio_e_invalido():
    with pytest.raises(ValueError, match="cadastro"):
        corrigir_endereco("Rua A", [])
