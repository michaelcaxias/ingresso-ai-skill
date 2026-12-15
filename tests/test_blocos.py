import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/ingresso-rapido/scripts"))
import ingressos  # noqa: E402


def mapa(fileiras, ocupados=(), tipo="Regular"):
    """Sala de brinquedo: line 1 é o fundo, a última letra fica longe da tela."""
    linhas = []
    for n, letra in enumerate(reversed("ABCDEF"[:fileiras]), 1):
        assentos = [{"line": n, "column": c, "label": f"{letra}{c}", "type": tipo,
                     "status": "Occupied" if f"{letra}{c}" in ocupados else "Available"}
                    for c in range(1, 7)]
        linhas.append({"line": n, "seats": assentos})
    return {"lines": linhas}


class Blocos(unittest.TestCase):
    def test_quatro_aceita_fila_e_dois_mais_dois(self):
        blocos, livres = ingressos.melhores_blocos(mapa(6), 4)
        self.assertEqual(livres, 36)
        self.assertEqual({b["forma"] for b in blocos}, {"em fila", "2+2"})

    def test_prefere_fileira_um_pouco_atras_e_no_meio(self):
        blocos, _ = ingressos.melhores_blocos(mapa(6), 2)
        self.assertEqual(sorted(blocos[0]["lugares"]), ["D3", "D4"])

    def test_nao_junta_lugares_separados_por_um_ocupado(self):
        ocupados = {f"{f}{c}" for f in "ABCDEF" for c in (2, 4, 6)}
        blocos, _ = ingressos.melhores_blocos(mapa(6, ocupados), 2)
        self.assertEqual(blocos, [])

    def test_ignora_poltronas_reservadas(self):
        _, livres = ingressos.melhores_blocos(mapa(6, tipo="Disability"), 2)
        self.assertEqual(livres, 0)


class Nomes(unittest.TestCase):
    def test_apelido_da_cidade(self):
        self.assertEqual(ingressos.apelido("São José dos Pinhais"), "sao-jose-dos-pinhais")


if __name__ == "__main__":
    unittest.main()
