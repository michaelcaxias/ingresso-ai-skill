# ingresso-ai-skill

Acha em segundos sessões de cinema no ingresso.com com lugares juntos, na sua cidade. Funciona no terminal e como skill do **Claude Code** e do **Codex**.

> Projeto **não oficial**, sem vínculo com o ingresso.com. Usa os mesmos endereços que o site usa para montar as páginas; eles podem mudar ou ser bloqueados. Confira os termos de uso do site. Só consulta: não usa login, não reserva e não compra.

## Exemplo

4 lugares juntos, dublado, em Curitiba, depois das 19h.

**Saída do script**

![Terminal com as três melhores sessões, poltronas, preços e links](docs/img/busca-terminal.png)

**Resposta resumida em tabela**

![Tabela com horário, cinema, poltronas e preço de quatro meias](docs/img/tabela-resposta.png)

> Prints de uma busca de dezembro de 2026. Lugares e preços mudam.

## Requisitos

Python 3.8 ou mais novo. Nenhuma biblioteca extra.

## Instalar como skill

```bash
git clone https://github.com/michaelcaxias/ingresso-ai-skill
cd ingresso-ai-skill
./install.sh
```

Abra uma sessão nova do Claude Code ou do Codex e peça, por exemplo:

> Acha 4 lugares juntos para Vingadores em Curitiba, amanhã depois das 19h, dublado.

Sem instalar: abra o Claude Code ou o Codex dentro da pasta clonada, que a skill já é reconhecida pelos links em `.claude/skills` e `.agents/skills` (no Windows os links podem não funcionar; use a cópia abaixo).

No Windows, copie a pasta `skills/ingresso-rapido` para `%USERPROFILE%\.claude\skills\` (Claude) ou `%USERPROFILE%\.agents\skills\` (Codex).

## Usar sem IA

```bash
python3 skills/ingresso-rapido/scripts/ingressos.py --cidade "São Paulo" \
  --filme vingadores-doutor-destino --data 2026-12-16 --depois 19:00 --lugares 4 --audio dublado
```

Use `--help` para ver as opções.

## Como funciona

1. Descobre os códigos da cidade e do filme.
2. Baixa as sessões do dia.
3. Lê o mapa de assentos de cada uma, 6 por vez.
4. Procura lugares em fila ou em bloco (2+2, 3+3...) e ordena pela fileira e proximidade do centro.
5. Consulta o preço da meia das melhores.

Use com moderação: nada de rodar em repetição.

## Licença

MIT.
