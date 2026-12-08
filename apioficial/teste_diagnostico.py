"""Diagnóstico do número recebido não altera o processamento do webhook."""
import unittest
from unittest.mock import patch

import app


class TesteDiagnostico(unittest.TestCase):
    def test_numeros_e_ausencia_de_metadata(self):
        for recebido, esperado in [('123', 'igual'), ('456', 'diferente'), (None, 'indisponivel'), ('dado pessoal', 'indisponivel')]:
            with self.subTest(recebido=recebido), patch.object(app.sender, 'PHONE_ID', '123'), \
                    patch.object(app, 'processar') as processar, patch.object(app.log, 'info') as info, \
                    patch.object(app, 'APP_SECRET', ''):
                metadata = {'phone_number_id': recebido} if recebido is not None else {}
                mensagem = {'id': 'teste', 'from': 'privado', 'type': 'text', 'text': {'body': 'privado'}}
                data = {'object': 'whatsapp_business_account', 'entry': [{'changes': [{'value': {'metadata': metadata, 'messages': [mensagem]}}]}]}
                response = app.app.test_client().post('/webhook', json=data)
                self.assertEqual(response.status_code, 200)
                processar.assert_called_once()
                args = info.call_args.args
                self.assertEqual(args[-1], esperado)
                self.assertNotIn('privado', repr(args))
                self.assertNotIn('dado pessoal', repr(args))

    def test_evento_de_status_nao_gera_log_de_mensagem(self):
        with patch.object(app.log, 'info') as info, patch.object(app, 'APP_SECRET', ''):
            data = {'object': 'whatsapp_business_account', 'entry': [{'changes': [{'value': {'statuses': [{'id': 'x'}]}}]}]}
            self.assertEqual(app.app.test_client().post('/webhook', json=data).status_code, 200)
            info.assert_not_called()


if __name__ == '__main__':
    unittest.main()
