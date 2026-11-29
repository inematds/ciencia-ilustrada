# Afirmações e fontes — "Quanta água existe na Terra?"

Passo 3 do kit. Todo número que aparece na tela ou na voz está numa linha abaixo.
Confira com: `python3 ferramentas/validar_afirmacoes.py exemplos/agua`

Páginas lidas em 29/11/2026:
- USGS Water Science School, "How Much Water is There on Earth?" (página de 13/11/2019, tabela de Shiklomanov 1993):
  https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth
- NASA NSSDCA, Earth Fact Sheet: https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html

Tipos: **FONTE** = número dito pela fonte · **CÁLCULO** = conta nossa sobre números da fonte (a conta está na linha) ·
**ESTIMATIVA** = estimativa de cientista citada pela fonte.

| id | afirmação | na tela | tipo | fonte | conta |
|---|---|---|---|---|---|
| A1 | Os oceanos, mares e baías guardam cerca de 96,5% de toda a água da Terra | 96,5% | FONTE | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | — |
| A2 | Toda a água da Terra (oceanos, gelo, lagos, rios, subsolo e vapor do ar) soma cerca de 1.386 milhões de km³ | 1.386 milhões de km³ | FONTE | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | — |
| A3 | Reunida numa esfera, essa água teria cerca de 1.385 km de diâmetro | 1.385 km | FONTE | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | — |
| A4 | O diâmetro médio da Terra é de cerca de 12.742 km | 12.742 km | CÁLCULO | https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html | 2 × raio volumétrico médio (6.371,0 km) = 12.742 km |
| A5 | A água doce e líquida (subsolo doce + lagos doces + pântanos + rios) soma cerca de 10,6 milhões de km³ e caberia numa esfera de cerca de 273 km | 273 km | CÁLCULO | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | V = 10.530.000 + 91.000 + 11.470 + 2.120 = 10.634.590 km³ (linhas da tabela USGS); d = (6V/π)^(1/3) = 272,8 km |
| A6 | A água doce e líquida é menos de 1% de toda a água da Terra | menos de 1% | CÁLCULO | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | 10.634.590 ÷ 1.386.000.000 = 0,77% |
| A7 | Na mesma escala da Terra, a esfera de toda a água tem cerca de 11% do diâmetro do planeta (o desenho da cena 5 usa esta proporção) | em escala | CÁLCULO | https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html | 1.385 ÷ 12.742 = 0,109 (esfera doce: 273 ÷ 12.742 = 0,021) |
| A8 | A água que as pessoas usam todo dia vem da água doce de rios, lagos e do subsolo | (só na voz) | FONTE | https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth | "The freshwater resources … streams, rivers, lakes, and groundwater, provide people with the water they need every day" |

## Cenas fora de escala (selo "esquemático — fora de escala" na tela)
- `copo`, `casa`, `cidade`: tamanhos desenhados para contar a história, não medidos.
- `oceanos`: o planeta é desenhado; os continentes são formas simplificadas, não um mapa.
- `esfera` e `doce`: **em escala** entre si e com a Terra (A7). Selo "em escala" na tela.

## Deixado de fora (sem fonte segura ou fora do assunto)
- Quantos litros tem um copo, quanta água uma casa ou uma cidade usa: não entra número nas cenas `copo`, `casa`, `cidade`.
- Água no corpo humano e "quanto tempo a água fica no oceano": fora do roteiro.
