---
name: ingresso-rapido
description: Procura sessões de cinema no ingresso.com com lugares juntos (em fila ou 2+2), filtrando por cidade, filme, data, horário e áudio, com preço da meia e link. Use quando o usuário pedir para achar ingresso, sessão ou poltrona de cinema no Brasil.
---

# Ingresso rápido

Use o script `scripts/ingressos.py` desta pasta. Não navegue nem clique no site para procurar.

## Antes de rodar

Precisa de cidade, filme, data e quantidade de lugares. Pergunte só o que faltar. Horário e dublado/legendado são opcionais. "Amanhã" e "sexta" viram uma data AAAA-MM-DD a partir da data de hoje.

## Como rodar

```bash
python3 <pasta-desta-skill>/scripts/ingressos.py --cidade "Curitiba" --filme vingadores-doutor-destino \
  --data 2026-12-16 --depois 19:00 --lugares 4 --audio dublado
```

- `--filme` aceita o nome ou o trecho do link (`ingresso.com/filme/<trecho>`).
- Também há `--antes HH:MM`, `--top N` e `--json`.

## Ao responder

- Dê uma recomendação e até 3 alternativas, com horário, cinema, lugares, preço total e link.
- A meia exige comprovante de cada pessoa que a usar. Sem direito, o valor é o da inteira.
- Sessões entre 00:00 e 05:00 são de madrugada, na virada para o dia seguinte. Avise.
- Diga quantas sessões não carregaram, se houver.
- Os lugares são uma foto do momento da consulta.
- A ordem considera fileira e proximidade do centro, não a qualidade da sala.

## Limites

Somente consulta. Não selecione assento, não compre e não preencha dados de pagamento ou documentos. Entregue o link para a pessoa concluir. Não rode a busca em repetição.

Se o script falhar, mostre o erro: a API não é oficial para terceiros e pode ter mudado.
