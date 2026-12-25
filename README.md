# video-estilo-reel-com-motion-graphics

Dois vídeos de Natal (1080×1920, 12 s) em que as cabeças dos gatos formam uma árvore, no ritmo da música.

| Arquivo | O que é |
|---|---|
| `videos/1-arvore-de-gatos-modelo-original.mp4` | Versão fiel ao reel de referência: fundo preto estrelado, guirlanda e enfeites |
| `videos/2-arvore-de-gatos-motion-graphics.mp4` | Versão motion graphics: fundos coloridos, pisca-pisca, letras animadas e gorros |

Referência: https://www.instagram.com/reel/DhDiAvkJJts/ (o vídeo original não está incluído aqui).

## Gerar os vídeos de novo

Precisa de Node, Python 3, ffmpeg e Playwright com Chromium (`npm i -g playwright && playwright install chromium`).

```bash
npm install
pip install -r requirements.txt
NODE_PATH=$(npm root -g) bash build.sh
```

## O que mudar em cada arquivo

- `scene.html`: as duas animações. Textos, cores, posição dos gatos e tempos ficam aqui (`fiel` = vídeo 1, `mgDraw` = vídeo 2).
- `music.py`: trilha "Jingle Bells" (domínio público) e efeitos sonoros, gerados por código.
- `render.js`: transforma a animação em vídeo. `build.sh`: roda tudo.
- `src/`: fotos originais. `heads/`: cabeças já recortadas, usadas na animação.

## Trocar ou incluir uma foto

1. Baixe o modelo de recorte (224 MB) para `models/birefnet.onnx`:
   https://github.com/danielgatis/rembg/releases/download/v0.0.0/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx
2. Coloque a foto em `src/` e ajuste a área em `matte.py`.
3. Rode `mkdir -p mat && python3 matte.py calico tabby siamese tabby2 white2 white`. Se faltar memória, rode um gato por vez.
4. Ajuste o contorno em `heads.py` e rode `python3 heads.py`.

## Créditos

Emojis: Fluent Emoji (Microsoft), via `@lobehub/fluent-emoji-3d`. Fontes: Lilita One e Caveat Brush, via Fontsource.
