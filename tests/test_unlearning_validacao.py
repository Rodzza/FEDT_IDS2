"""Testes da exclusão do cliente esquecido (unlearning) na validação do servidor.

Verifica que, após o bloqueio do cliente dominante, a estratégia de agregação
mantém a exclusão mesmo depois do reset do servidor feito ao fim de cada round.
Sem essa exclusão, a validação voltaria a usar os dados do cliente esquecido.

Executar a partir da raiz do projeto:
    .venv/bin/python -m unittest tests.test_unlearning_validacao -v
"""

import unittest
from unittest import mock

import numpy as np

from fedt import server as server_module
from fedt import utils
from fedt.fedforest import FedForest


class _Sentinela(Exception):
    """Interrompe a agregação logo após a chamada de validação, sem treinar nada."""


def _servidor_no_round(round_idx, blocked_clients):
    """Cria um FedT sem passar pelo __init__ (que carrega o dataset completo)
    e executa apenas o reset real do servidor."""
    servidor = object.__new__(server_module.FedT)
    servidor.round = round_idx
    servidor.blocked_clients = set(blocked_clients)
    servidor.unlearning_enabled = True
    servidor.unlearning_round = 20
    servidor.dominant_client_id = 0
    servidor.aggregation_strategy = "best_trees"
    servidor.aggregation_time = 0.0
    servidor.runtime_clients = []
    # O reset apaga esses atributos antes de recriá-los; eles precisam existir.
    servidor.model = None
    servidor.global_trees = None
    servidor.strategy = None

    dados_fake = (np.zeros((3, 2)), np.array([0, 1, 2]))
    with mock.patch.object(utils, "load_dataset_for_server", return_value=dados_fake):
        servidor._reset_server_sync()
    return servidor


def _excluidos_usados_na_validacao(servidor):
    """Chama a estratégia real de seleção e captura qual exclusão ela passa
    à validação do servidor."""
    capturado = {}

    def validacao_falsa(excluded_clients=None):
        capturado["excluded"] = excluded_clients
        raise _Sentinela()

    with mock.patch.object(utils, "load_server_side_validation_data", side_effect=validacao_falsa):
        try:
            servidor.strategy.aggregate_fit_best_trees_strategy([])
        except _Sentinela:
            pass
        else:
            raise AssertionError("A validação deveria ter sido chamada")
    return capturado["excluded"]


class TestExclusaoAposReset(unittest.TestCase):

    def test_round_21_apos_reset_mantem_cliente_0_excluido(self):
        # Reset ao fim do round 20: o cliente 0 já está bloqueado.
        servidor = _servidor_no_round(21, blocked_clients={0})

        self.assertIsInstance(servidor.strategy, FedForest)
        self.assertEqual(servidor.strategy.excluded_clients, {0})
        self.assertEqual(_excluidos_usados_na_validacao(servidor), {0})

    def test_round_antes_do_bloqueio_nao_exclui_ninguem(self):
        # Antes do bloqueio o comportamento deve continuar o mesmo de antes:
        # nenhuma exclusão, validação com todos os clientes.
        servidor = _servidor_no_round(5, blocked_clients=set())

        self.assertIsNone(servidor.strategy.excluded_clients)
        self.assertIsNone(_excluidos_usados_na_validacao(servidor))

    def test_exclusao_persiste_em_resets_sucessivos(self):
        # Dois resets seguidos (rounds 21 e 22) devem continuar excluindo o cliente 0.
        servidor = _servidor_no_round(21, blocked_clients={0})
        servidor.round = 22
        dados_fake = (np.zeros((3, 2)), np.array([0, 1, 2]))
        with mock.patch.object(utils, "load_dataset_for_server", return_value=dados_fake):
            servidor._reset_server_sync()

        self.assertEqual(_excluidos_usados_na_validacao(servidor), {0})


if __name__ == "__main__":
    unittest.main()
