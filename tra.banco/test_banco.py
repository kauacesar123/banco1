import random
import pytest
from banco import simular, espera_media, cliente_chegou, transacao


def chegadas_nos_instantes(*instantes):
    """ Cria uma função cliente_chegou que só devolve True
    nos instantes informados (1ª chamada = instante 0, 2ª = instante 1, ...).
    Assim a simulação fica previsível. """
    relogio = {"c": 0}

    def chegou():
        resultado = relogio["c"] in instantes
        relogio["c"] += 1
        return resultado

    return chegou


def transacao_fixa(segundos):
    return lambda: segundos


# ---------- funções aleatórias ----------

def test_transacao_devolve_tempos_validos():
    random.seed(1)
    tempos = {transacao() for _ in range(300)}
    assert tempos == {60, 90, 120}


def test_cliente_chegou_probabilidade_aproximada():
    random.seed(1)
    n = 30000
    chegadas = sum(cliente_chegou() for _ in range(n))
    assert 800 < chegadas < 1200  # esperado: n/30 = 1000


# ---------- simulação controlada ----------

def test_sem_clientes():
    t, e = simular(fim=100, cliente_chegou=lambda: False)
    assert t == 0
    assert e == 0
    assert espera_media(t, e) == 0.0


def test_um_cliente_e_atendido_sem_esperar():
    t, e = simular(fim=100,
                   cliente_chegou=chegadas_nos_instantes(0),
                   transacao=transacao_fixa(60))
    assert t == 1
    assert e == 0


def test_tres_guiches_atendem_tres_clientes_sem_espera():
    t, e = simular(fim=100,
                   cliente_chegou=chegadas_nos_instantes(0, 1, 2),
                   transacao=transacao_fixa(60))
    assert t == 3
    assert e == 0


def test_quarto_cliente_espera_guiche_liberar():
    # Os 3 primeiros ocupam os guichês por 60 s (instantes 0, 1 e 2).
    # O 4º chega no instante 3 e só é atendido no instante 60,
    # quando o 1º guichê fica livre: espera de 57 s.
    t, e = simular(fim=100,
                   cliente_chegou=chegadas_nos_instantes(0, 1, 2, 3),
                   transacao=transacao_fixa(60))
    assert t == 4
    assert e == pytest.approx(57 / 60)
    assert espera_media(t, e) == pytest.approx(57 / 60 / 4)


def test_um_guiche_so():
    # Com 1 guichê e transações de 10 s, clientes chegando em 0, 1 e 2
    # são atendidos em 0, 10 e 20: esperas de 0, 9 e 18 segundos.
    t, e = simular(fim=50, num_guiches=1,
                   cliente_chegou=chegadas_nos_instantes(0, 1, 2),
                   transacao=transacao_fixa(10))
    assert t == 3
    assert e == pytest.approx((0 + 9 + 18) / 60)


def test_ninguem_entra_depois_do_expediente():
    # Chega um cliente por segundo, mas o expediente dura só 10 s:
    # exatamente 10 clientes entram.
    t, e = simular(fim=10, cliente_chegou=lambda: True,
                   transacao=transacao_fixa(60))
    assert t == 10


def test_fila_e_esvaziada_apos_o_expediente():
    # Clientes ainda na fila ao fim do expediente também são atendidos.
    # 1 guichê, 5 clientes (instantes 0..4), 100 s cada:
    # o último só é atendido no instante 400, bem depois do fim (5).
    t, e = simular(fim=5, num_guiches=1, cliente_chegou=lambda: True,
                   transacao=transacao_fixa(100))
    assert t == 5
    esperas = [0, 99, 198, 297, 396]
    assert e == pytest.approx(sum(esperas) / 60)


# ---------- simulação completa (aleatória) ----------

def test_simulacao_completa_reproduzivel():
    random.seed(42)
    resultado1 = simular()
    random.seed(42)
    resultado2 = simular()
    assert resultado1 == resultado2


def test_simulacao_completa_valores_plausiveis():
    random.seed(42)
    t, e = simular()
    # chegam em média 14400/30 = 480 clientes
    assert 380 < t < 580
    assert e >= 0
    assert espera_media(t, e) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])   
