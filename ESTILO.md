# ESTILO.md — ciência ilustrada (guia de estilo próprio do kit)

Cole este arquivo na sessão e diga: `Use o ESTILO.md para o visual.` Os valores vêm de `componentes/tokens.css` e
`componentes/base.css`: mudou lá, mude aqui.

## A ideia
Um **mundo de dia, ilustrado em vetor 2D**: formas arredondadas, cores chapadas com uma sombra simples, linhas grossas
de ponta redonda. Um mascote, o **Pipo**, aparece no começo e no fim e é a medida humana da história. A escala cresce
com a câmera se afastando de uma **âncora** que a pessoa reconhece (o copo do Pipo), e as cenas de planeta passam para
um espaço ardósia (nunca preto puro). Sem brilho, sem neon, sem degradê chamativo.

## Paleta (tokens em `componentes/tokens.css`)
| Papel | Token | Hex |
|---|---|---|
| Céu (fundo de dia) | `--ceu` / `--ceu-2` | `#E3F1F4` / `#C6E2EA` |
| Chão | `--chao` / `--chao-2` | `#CFE3B5` / `#A9CB86` |
| Parede / cozinha | `--parede` / `--parede-2` | `#F6EBDD` / `#E8D6C0` |
| Madeira | `--madeira` / `--madeira-2` | `#C98B56` / `#A86C3D` |
| Água | `--agua` · `--agua-funda` · `--agua-clara` · `--agua-brilho` | `#2A7BD8` · `#1B5DAE` · `#8CC8F2` · `#E4F3FD` |
| Gelo | `--gelo` | `#F4FAFD` |
| Terra, argila, seco | `--argila` / `--argila-2` / `--seco` | `#D9A066` / `#B97A44` / `#E6CFA8` |
| Vegetação | `--mato` / `--mato-2` | `#7DB85A` / `#5C9440` |
| Espaço (só cenas de planeta) | `--espaco` / `--espaco-2` | `#1F2B36` / `#2C3B47` |
| Pipo | `--pipo` / `--pipo-2` / `--pipo-barriga` | `#9BD04B` / `#6FA52E` / `#D7EFA9` |
| Texto | `--tinta` / `--tinta-2` | `#20303A` / `#4A5E6A` |
| Acento (marca INEMA) | `--acento` | `#FACC15` — em fundo claro só como **preenchimento** (marca-texto, botão); letra amarela só em fundo escuro |

Regras: cor só por token (nada de hex solto no SVG; `CI.cor('--token')` para tween de cor). Informação nunca só pela cor:
sempre um rótulo junto. Uma cor quente de destaque por quadro (o amarelo), no número principal.

## Tipografia
| Uso | Fonte | Tamanho (1920×1080) |
|---|---|---|
| Título da capa, CTA | **Sora** 800 | 92 px (título), 54–64 px (CTA) |
| Rótulos, legenda, selo, fonte | **Fredoka** 700/400 (arredondada) | rótulo 46 px · 2ª linha 38 px · legenda 60 px · selo 34 px · fonte 32 px |

Nada abaixo de 32 px em 16:9. Fredoka só tem o alfabeto latino: evite `≈` e `→` (escreva "cerca de", use uma guia).

## Composição
- 16:9: área de ação 90% (96 px de margem lateral, 54 px em cima/embaixo) para todo rótulo; área de título 80%
  (192 px / 108 px) para título e legenda. A conferência mede isso no vídeo pronto.
- Selo de escala no canto de cima à esquerda; fonte no canto de cima à direita; legenda embaixo no centro (y 862–958).
- Um assunto por quadro. Rótulo perto do objeto, com guia curta quando não cabe ao lado. Nada de três cartões em fila.
- O objeto que explica é grande; o texto é pequeno perto dele.
- 9:16: mesmas peças, quadro 1080×1920; legenda no terço de baixo (acima dos botões do app), rótulos no meio.

## Animação
- **Causa antes de consequência**: a torneira abre → a gota cai → o copo enche; as gotas saem do planeta → o mar seca → a esfera cresce.
- **Antecipação curta** só quando há ação (o Pipo olha para o copo antes de a gota cair). Sem quique gratuito, sem pulsar.
- Easing: entrada `power2.out` (0,4 s, sobe 14 px), saída `power1.in` (0,3 s), câmera `sine.inOut` com velocidade
  constante em log (`CI.camera`). Dissolve de 0,5 s entre imagens diferentes.
- **Câmera de escala**: uma imagem, um movimento, sempre afastando (zoom ≤ 1,25× quando há texto desenhado na arte);
  para chegar perto de algo, corte para outra cena.
- Troca de conteúdo a cada 2–4 s (rótulo, câmera, objeto). Partículas e estrelas sutis, com semente, paradas ou lentas.

## Texto
- Rótulo: 1–4 palavras, perto do objeto, aparece quando a voz nomeia a coisa.
- Legenda: separada dos rótulos (caixa escura embaixo), até 7 palavras / 32 letras, cortada em lugar natural
  (nunca depois de "a", "de", "que"), presa à palavra falada; palavra-chave em amarelo. Escolha do kit: legenda um pouco
  mais longa que a de reel para dar tempo de ler.
- Todo número na tela tem linha em `afirmacoes-e-fontes.md` e a fonte no canto do quadro.
- Tempo de leitura (regra do `checar-leitura.mjs`): máx(1,5 s; 1 s + 0,3 s × palavras; 1 s + letras ÷ 15).
- **Cheque no tamanho do celular**: reduza os quadros a 400 px de largura e leia.

## O mascote Pipo
Corpo redondo verde-limão, barriga clara, olhos grandes, bochechas, antena com bolinha amarela. Expressões:
`neutro`, `feliz`, `surpreso`, `pensativo`. Poses: `parado`, `apontando`, `segurando`. Quadro 300×380, pé em y = 370.
Ele é a escala humana e quem reage; nunca explica no lugar do desenho. Desenho em `componentes/ci.js` (`CI.mascote`).

## Som
Voz local, música feita em código ~22 dB abaixo da voz enquanto ela fala, mistura em −14 LUFS e pico ≤ −1 dBTP.
Sem efeito sonoro no meio.

## Proibido
Brilho/bloom, neon, preto puro, degradê roxo, emoji na tela, número sem fonte, cena fora de escala sem selo,
câmera que aproxima e afasta a mesma imagem, texto menor que 32 px, a palavra "morte", logo ou personagem de terceiros.
