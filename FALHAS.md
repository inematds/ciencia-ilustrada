# FALHAS — ciencia-ilustrada

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-11-30 | A edição do quadro `k2-agua` pelo image_gen redesenhou detalhes da Terra | Compor somente a água gerada sobre `k1-terra.png` | prompt |
| 2026-11-29 | 2 s de silêncio depois de "caixa d'água": Whisper ouviu "d 'água", a palavra do fim ficou sem par e foi esticada até o fim do arquivo | `_alinhar.py`: palavra do fim sem par termina em ~0,45 s/palavra, não no fim do arquivo | infra |
| 2026-11-29 | `voz.py` refazia 3× frases com número ("96,5%" ouvido × "noventa e seis…" escrito) | semelhança também letra a letra e contra o texto da tela (`alt`) | infra |
| 2026-11-29 | `final.wav` saía 0,09 s mais curto que o vídeo | `loudnorm` e `apad` em dois passos do ffmpeg | infra |
| 2026-11-29 | trilha `<audio>` com duração velha depois de mudar a voz | `montar.py` atualiza também o `data-duration` do `<audio>` | infra |
| 2026-11-29 | validador não achava os selos (id `cena-x` cortado errado) | `i[len("cena-"):]` no lugar de `i[3:]` | infra |
| 2026-11-29 | legenda de 3 palavras piscava (< 1 s) e cortava em "a", "de", "que" | cortes equilibrados por custo (pontuação, palavra fraca, tempo mínimo) | prompt |
