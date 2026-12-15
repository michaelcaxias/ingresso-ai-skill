# ingresso-ai-skill

Skill para Claude Code e Codex que procura sessões no ingresso.com com lugares juntos.

## Para procurar ingresso

Siga `skills/ingresso-rapido/SKILL.md`. O script é `skills/ingresso-rapido/scripts/ingressos.py`.

## Para mexer no código

- Python 3.8+, só biblioteca padrão.
- `skills/ingresso-rapido/` é a fonte única. `.claude/skills` e `.agents/skills` são links para ela.
- Antes de concluir: `python3 -m unittest discover -s tests`. Os testes não usam rede.
- O projeto só consulta. Não adicione login, seleção de assento, compra ou coleta de dados.
- Textos para o usuário em português.
