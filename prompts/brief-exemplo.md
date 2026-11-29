# Brief de exemplo (copie, troque e cole na sessão)

Salve como `exemplos/<id>/brief.yaml` e confira com `python3 ferramentas/validar_brief.py exemplos/<id>/brief.yaml`.

```yaml
id: ceu-azul                       # nome da pasta: minúsculas, números e hífen
pergunta: "Por que o céu é azul?"
idioma: pt-BR                      # pt-BR · en · es
duracao_s: 50                      # 20 a 180; a voz decide o valor final
formato: "16:9"                    # "16:9" · "9:16" · "ambos"
audio: voz                         # voz = narração + legenda · legenda = só legenda e música
voz: nei                           # nome do arquivo .wav da sua voz (pasta de vozes do inemavox)
musica: tranquila                  # tranquila · nenhuma
publico: "professor de ciências do fundamental, 30+"

chamada:                           # vem antes do roteiro
  publico_ja_sabe: nao
  dor_ou_desejo: desejo
  quem: "você, que já ouviu 'é o reflexo do mar' e desconfiou"
  nucleo: "O céu é azul por causa do jeito que o ar espalha a luz do Sol. Vou mostrar isso com um feixe de luz."
  por_que_importa: "A resposta errada do mar ainda aparece em sala de aula."
  metodo: null
  formato: pergunta

ancora: "o Pipo olhando para cima, no quintal"
escala: ["o quintal", "a camada de ar", "um raio de sol", "as cores separadas"]
cta: "grátis no inema.club"
```

Pedido para colar depois do brief:

```text
Use o kit ciencia-ilustrada (leia SKILL.md e ESTILO.md). O brief está em exemplos/ceu-azul/brief.yaml.
Faça o passo 2 (roteiro.json + storyboard.md) copiando a forma de exemplos/agua/ e PARE para eu aprovar.
```
