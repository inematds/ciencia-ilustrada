# PLAYBOOK — da pasta vazia ao vídeo ilustrado pronto

Este é o manual prático. Ele parte de uma pasta vazia e termina com um MP4 conferido. Cada passo diz o comando, o que
aparece na tela e o que colar no Claude Code ou no Codex. Os exemplos usam o vídeo-modelo `exemplos/agua/`.

🧠 você decide · ⚙️ um script faz · 🤖 o Claude Code/Codex faz

---

## 0. O que você precisa no computador

| Coisa | Como conferir | Se faltar |
|---|---|---|
| Node.js 22+ | `node --version` | instale de nodejs.org |
| ffmpeg | `ffmpeg -version` | `sudo apt install ffmpeg` (Linux) · `brew install ffmpeg` (Mac) |
| Python 3 + numpy, scipy, pyyaml | `python3 -c "import numpy, scipy, yaml"` | `python3 -m pip install numpy scipy pyyaml` |
| HyperFrames | `npx hyperframes --version` | baixa sozinho na 1ª vez |
| Playwright + Chromium (só o teste de leitura) | `npx playwright --version` | `npm install -g playwright && npx playwright install chromium` |
| Voz local (opcional) | inemavox com Chatterbox + Whisper e a sua voz em `.wav` | sem ela, faça só com legenda (`--sem-voz`) |

Nada disso usa API paga nem chave.

## 1. Da pasta vazia ao kit instalado

```bash
mkdir -p ~/projetos && cd ~/projetos
git clone <endereço-do-kit> ciencia-ilustrada     # ou copie a pasta do kit para cá
cd ciencia-ilustrada
bash instalar.sh                                  # copia a skill para ~/.claude/skills e ~/.codex/skills
bash testar.sh                                    # deve terminar em "OK"
```

A árvore que você tem agora:

```text
ciencia-ilustrada/
├── SKILL.md                 o processo e as regras (a skill)
├── ESTILO.md                o guia de estilo: paleta, tipo, composição, animação, texto
├── README.md · PLAYBOOK.md · LICENSE
├── instalar.sh · testar.sh
├── prompts/
│   ├── guia-de-estilo.md    o pedido para colar numa sessão
│   └── brief-exemplo.md     um brief modelo
├── componentes/             a biblioteca (é copiada para dentro de cada vídeo)
│   ├── tokens.css           cores e tamanhos de letra
│   ├── base.css             rótulo, legenda, selo, fonte, título, CTA
│   ├── ci.js                câmera de escala, mascote Pipo, fluxo de gotas, estrelas, legenda, tempo
│   ├── lib/gsap.min.js      animação (local: funciona sem internet)
│   └── fontes/              Sora (títulos) e Fredoka (arredondada)
├── ferramentas/             os scripts ⚙️
│   ├── validar_brief.py · validar_afirmacoes.py
│   ├── voz.py · _alinhar.py           voz local + tempo de cada palavra
│   ├── montar.py · leitura.py         relógio do vídeo e legenda (com ou sem voz)
│   ├── mezcla.py                      música em código + mistura
│   ├── preparar.py                    copia a biblioteca para o vídeo
│   ├── render.py                      render em trechos + som + compressão
│   ├── conferir.py · checar-leitura.mjs · folha.py
├── tests/                   a suíte de testes
└── exemplos/agua/           o vídeo-modelo completo
```

## 2. Um vídeo novo: a pasta dele

```bash
mkdir -p exemplos/ceu-azul
cp exemplos/agua/brief.yaml exemplos/ceu-azul/brief.yaml    # depois troque os campos (modelo comentado em prompts/brief-exemplo.md)
```

No fim, a pasta do vídeo fica assim:

```text
exemplos/ceu-azul/
├── brief.yaml                 passo 1  (🧠 + 🤖)
├── roteiro.json               passo 2  (🤖 → 🧠 aprova)
├── storyboard.md              passo 2
├── afirmacoes-e-fontes.md     passo 3
├── PORTOES.md                 o registro de cada aprovação
├── voz/ceu-azul/tempos.json   passo 4  (voz.wav fica fora do git)
├── tempos-final.json · js/tempos.js
├── audio/final.wav            (fora do git)
├── componentes/               cópia da biblioteca (preparar.py)
├── index.html                 a página do HyperFrames
├── estilo/quadro-1..3.png · estilo/celular-400px.png
├── amostra.mp4                ~10 s
└── final/video-final.mp4 · folha-final.jpg · folha-celular.jpg · conferencia.json
```

## 3. O que vai em cada arquivo

**brief.yaml** — copie de `prompts/brief-exemplo.md`. Campos obrigatórios: `id`, `pergunta`, `idioma`, `duracao_s`,
`formato` ("16:9", "9:16" ou "ambos"), `audio` (voz ou legenda), `chamada` (publico_ja_sabe, dor_ou_desejo, quem,
nucleo, por_que_importa, formato), `ancora`, `cta`.

**roteiro.json** — blocos (= cenas) com frases. Cada frase: `id`, `texto` (o que a voz fala, número por extenso),
`pausa_depois` (opcional: respiro maior depois dela, para a imagem acontecer),
`tela` (o que a legenda mostra, número em algarismo), `destaques` (palavras em amarelo), `afirmacoes` (ids das fontes)
e, se a frase já está escrita na tela, `"legenda": false`. Campos do topo: `id`, `voz`, `pausa`, `intervalo_blocos`,
`atraso` (silêncio antes da 1ª fala), `cauda` (tempo depois da última), `dicionario` (como a voz deve ler uma palavra).

**storyboard.md** — uma tabela: `| # | cena (id) | fala | o que se vê | o que se move | rótulos | escala |`.
A coluna `escala` diz `esquemático` ou `em escala`: o validador cobra o selo certo na página.

**afirmacoes-e-fontes.md** — uma tabela: `| id | afirmação | na tela | tipo | fonte | conta |`. Tipo FONTE, CÁLCULO ou
ESTIMATIVA. A coluna "na tela" tem o número exatamente como aparece no vídeo.

**index.html** — copie `exemplos/agua/index.html` e troque a arte e os textos (ver `SKILL.md` › "Como montar a página").

## 4. Os comandos, em ordem

```bash
V=exemplos/ceu-azul
python3 ferramentas/validar_brief.py $V/brief.yaml                    # ✓ "brief OK"
# … 🤖 escreve roteiro.json e storyboard.md; 🧠 aprova (Portão 1)
# … 🤖 escreve afirmacoes-e-fontes.md
python3 ferramentas/validar_afirmacoes.py $V                          # ✓ "todo número da tela tem fonte"  (Portão 2)
python3 ferramentas/voz.py --projeto $V $V/roteiro.json               # voz local (pule se for só legenda)
python3 ferramentas/montar.py --projeto $V                            # ou: --sem-voz
python3 ferramentas/mezcla.py --projeto $V                            # música + mistura −14 LUFS
python3 ferramentas/preparar.py --projeto $V                          # copia componentes/
# … 🤖 desenha index.html
(cd $V && npx hyperframes check)                                      # 0 erros
(cd $V && npx hyperframes snapshot --at 2,15,35 --no-end -o .hyperframes/q)   # quadros de estilo
python3 ferramentas/render.py --projeto $V --amostra 24 34            # amostra de 10 s
node ferramentas/checar-leitura.mjs --project $V --step 0.1           # 0 textos curtos   (Portão 3)
python3 ferramentas/render.py --projeto $V                            # vídeo completo em trechos
python3 ferramentas/conferir.py --projeto $V                          # "PRONTO"
python3 ferramentas/folha.py --projeto $V --celular                   # folha de contato  (Portão 4)
```

Render pesado num computador com pouca memória: o `render.py` já usa `systemd-run -p MemoryMax=12G` e `timeout` quando
existem. Para pôr numa fila: `CI_FILA="fila-vaga render meu-video --" python3 ferramentas/render.py --projeto $V`.

## 5. Prompts para colar

**Começar um vídeo** (cole o arquivo inteiro `prompts/guia-de-estilo.md` e troque a PERGUNTA).

**Pedir só o roteiro:**
```text
Use o kit ciencia-ilustrada (leia SKILL.md e ESTILO.md e o exemplo exemplos/agua/). O brief está em
exemplos/<id>/brief.yaml. Escreva roteiro.json e storyboard.md no mesmo formato do exemplo: 6 a 8 cenas, 110 a 140
palavras, número por extenso no "texto" e em algarismo no "tela". A câmera só se afasta a partir da âncora do brief.
PARE e me mostre o storyboard em tabela.
```

**Pedir as fontes:**
```text
Faça exemplos/<id>/afirmacoes-e-fontes.md: cada número do roteiro com a URL de um órgão oficial, universidade ou artigo.
Abra a página e confira o valor de hoje. Conta sua = CÁLCULO com a conta escrita. Sem fonte, tire o número do roteiro.
Rode ferramentas/validar_afirmacoes.py e me mostre o resultado.
```

**Pedir os quadros de estilo:**
```text
Monte exemplos/<id>/index.html copiando exemplos/agua/index.html e trocando a arte (SVG, tokens do ESTILO.md) e os textos.
Rode npx hyperframes check, tire 3 quadros (capa, meio, cena em escala) para estilo/quadro-1..3.png, junte os três a
400 px de largura em estilo/celular-400px.png, renderize a amostra de 10 s e rode o checar-leitura. Olhe as imagens
e me diga o que corrigiria. PARE para eu aprovar.
```

**Corrigir uma coisa:**
```text
Mude só <isto> para <aquilo>. Mantenha o resto. Tire o quadro de novo no mesmo segundo e me mostre.
```

**Fechar:**
```text
Renderize o vídeo completo (ferramentas/render.py), rode conferir.py e folha.py --celular. Só diga pronto se
final/conferencia.json estiver "pronto": true; senão, diga o que falhou.
```

## 6. Testes

```bash
bash testar.sh
```
O que cada arquivo prova:

| Arquivo | Prova que |
|---|---|
| `tests/test_brief.py` | o brief incompleto, com formato errado, CTA pedindo comentário ou palavra proibida é recusado |
| `tests/test_afirmacoes.py` | número na legenda ou na página sem fonte falha; fonte sem URL, CÁLCULO sem conta e cena sem selo falham |
| `tests/test_leitura.py` | a conta do tempo de leitura, o relógio sem voz e os cortes da legenda |
| `tests/test_conferir.py` | MP4 sem áudio, com 25 fps, 720p, mudo, alto demais ou de duração errada é recusado; arquivo faltando e texto fora da área segura também |
| `tests/test_componentes.py` | a câmera recusa aproximar; o `checar-leitura` reprova um rótulo de 0,5 s; toda letra da tela existe na fonte |

## 7. Diagrama

```text
 pergunta ─► brief.yaml ─► roteiro.json + storyboard.md ─► [🧠 portão 1]
                                   │
                                   ▼
                       afirmacoes-e-fontes.md ─► validar_afirmacoes ─► [🧠 portão 2]
                                   │
       voz.py (local) ─► montar.py ─► mezcla.py ─► preparar.py ─► index.html (SVG + GSAP)
                                                                   │
                     quadros de estilo + 400 px + amostra 10 s + checar-leitura ─► [🧠 portão 3]
                                                                   │
                           render.py (trechos) ─► conferir.py ─► folha.py ─► [🧠 portão 4] ─► pronto
```

## 8. Agendamento

Este kit não roda sozinho de propósito: cada vídeo passa por quatro aprovações. O que dá para deixar rodando sem você
é o render de um vídeo já aprovado (passo 13 em diante), por exemplo à noite:

```bash
echo "cd $PWD && python3 ferramentas/render.py --projeto exemplos/<id> && python3 ferramentas/conferir.py --projeto exemplos/<id>" | at 23:00
```
