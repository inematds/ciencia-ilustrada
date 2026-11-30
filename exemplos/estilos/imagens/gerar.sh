#!/usr/bin/env bash
# 5 estilos só como imagem, mesma cena, Codex image_gen (assinatura). Uso: bash gerar.sh [id ...]
cd "$(dirname "$0")"
CENA="Cena de explicação de ciência: o planeta Terra flutuando no espaço e, ao lado dele, uma esfera azul de água bem menor (cerca de um nono do diâmetro da Terra) que representa toda a água do planeta reunida; dentro/junto dela uma gotinha minúscula representando a água doce. Fios de água saem dos oceanos da Terra e voam até a esfera. Composição horizontal 16:9 limpa, espaço livre à direita para rótulos que serão postos depois. SEM nenhum texto, letra, número ou logo na imagem."
declare -A E=(
 [07-cartoon-cinematic]="Estilo 3D cartoon cinematográfico de longa-metragem de animação: materiais macios, iluminação de estúdio com luz de recorte, profundidade de campo, cores ricas e calorosas, um pequeno mascote simpático (criatura verde redonda com antena) admirado olhando a esfera de água. Original, não copie personagens existentes."
 [08-voxel-mascot]="Estilo 3D voxel: tudo construído com cubinhos (Terra em voxels com oceanos, continentes e nuvens em blocos, esfera de água em voxels translúcidos azuis), um mascote voxel fofo (criatura verde com antena) apontando para a esfera. Iluminação suave global, sombras de oclusão, render isométrico-cinematográfico."
 [09-clay]="Estilo 3D de massinha (claymation): Terra e esfera de água modeladas em massinha com marcas de dedo e textura fosca, um mascote de massinha (criatura verde com antena) segurando um copinho, fundo de cartolina escura com estrelas de massinha, luz de estúdio suave como foto de stop-motion."
 [10-diorama]="Estilo diorama em miniatura aconchegante 3D: a cena montada sobre uma mesinha de madeira como maquete, a Terra como um globo pequeno detalhado, a esfera de água como uma bolha de vidro azul, fundo de céu estrelado pintado, luz quente de abajur, tilt-shift e profundidade de campo de macro, detalhes minúsculos encantadores."
 [11-motion-graphics]="Estilo 3D motion graphics moderno: render limpo e premium, Terra estilizada com materiais brilhantes e linhas de grade sutis, esfera de água em vidro azul com refração e cáusticas, partículas e anéis orbitais, fundo grafite escuro (#0c0c10) com um acento amarelo #FACC15 em um elemento gráfico, iluminação de produto, sensação de vídeo explicativo de tecnologia."
)
gera(){ id="$1"; [ -s "$id.png" ] && { echo "[$id] já existe"; return; }
  printf '%s' "Use sua ferramenta de geração de imagem (image_gen) para criar UMA imagem horizontal 16:9 e salve o PNG em $PWD/$id.png. Não edite nenhum outro arquivo.

$CENA

${E[$id]}" | timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox - > "$id.log" 2>&1
  [ -s "$id.png" ] && { rm -f "$id.log"; echo "[$id] ok"; } || echo "[$id] FALHOU (ver $id.log)"; }
IDS=("$@"); [ ${#IDS[@]} -eq 0 ] && IDS=("${!E[@]}")
for id in "${IDS[@]}"; do gera "$id" & sleep 2; [ $(jobs -r | wc -l) -ge 3 ] && wait -n; done; wait
