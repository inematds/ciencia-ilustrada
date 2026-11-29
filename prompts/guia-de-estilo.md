# Prompt: aplicar o estilo "ciência ilustrada"

Cole o bloco abaixo numa sessão do Claude Code ou do Codex aberta na pasta do kit. Troque só a linha da PERGUNTA.

```text
PERGUNTA: <escreva aqui a pergunta de ciência, ex.: "Por que o céu é azul?">

Você vai fazer um vídeo explicativo ilustrado com o kit ciencia-ilustrada desta pasta.
Leia primeiro SKILL.md e ESTILO.md, e depois exemplos/agua/ inteiro (é o modelo a copiar).

Regras de visual (do ESTILO.md, resumidas):
- Mundo de dia em vetor 2D: formas arredondadas, cores chapadas dos tokens de componentes/tokens.css,
  linhas grossas de ponta redonda. Espaço ardósia só em cena de planeta. Nada de brilho, neon ou preto puro.
- O mascote Pipo (CI.mascote) abre e fecha o vídeo e é a medida humana. Ele reage; quem explica é o desenho.
- Escolha UMA âncora que a pessoa reconhece e faça a escala crescer com a câmera se afastando dela (CI.camera só afasta).
  Para ver algo de perto, corte para outra cena com dissolve.
- Causa antes de consequência em toda animação. Sem quique, sem pulsar, sem zoom de vai-e-volta.
- Rótulo curto perto do objeto, legenda separada embaixo, número principal com marca-texto amarelo.
- Toda cena fora de escala com o selo "esquemático — fora de escala"; cena na proporção certa com "em escala".

Regras de conteúdo:
- Todo número com fonte confiável (órgão oficial, universidade, artigo) em afirmacoes-e-fontes.md.
  Conta sua = CÁLCULO com a conta escrita. Se não achar fonte, deixe o número de fora. Nunca invente.
- A primeira frase é a pergunta ou a dor/desejo de quem assiste, em "você". Sem "Imagine…" nem "Neste vídeo…".
- Fecho: "grátis no inema.club". Não peça comentário, palavra nem link.

Processo (pare em cada portão e me mostre):
1. brief.yaml → rode ferramentas/validar_brief.py.
2. roteiro.json + storyboard.md → PARE e espere minha aprovação.
3. afirmacoes-e-fontes.md → rode ferramentas/validar_afirmacoes.py.
4. voz.py, montar.py, mezcla.py, preparar.py; index.html com a biblioteca; npx hyperframes check = 0 erros.
5. Três quadros de estilo (estilo/quadro-1..3.png), os mesmos a 400 px de largura, amostra de ~10 s (render.py --amostra)
   e checar-leitura.mjs → PARE e espere minha aprovação.
6. render.py, conferir.py, folha.py --celular. Só diga "pronto" com final/conferencia.json em "pronto": true.
Registre cada decisão em PORTOES.md.
```
