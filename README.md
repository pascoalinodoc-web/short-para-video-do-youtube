# short-para-video-do-youtube

Short vertical (1080x1920, 30 s) do canal Zen Hertz Lab para o vídeo
[Ressonância Schumann 7,83 Hz](https://youtu.be/ZTKbfF0RRG8).

## Arquivos
- `build.py`: gera a animação e o fundo binaural
- `mix.sh`: adiciona a narração ao vídeo
- `thumb.jpg`: thumbnail do vídeo longo, usada como arte
- `voz/`: falas da narração (ElevenLabs, voz Theo)
- `textos_short_783hz.txt` / `.docx`: título, descrição, comentário fixado e tags

## Como gerar o vídeo
Precisa de ffmpeg, Python 3, Pillow e numpy. Para usar a mesma fonte (Anton):

    npm pack @fontsource/anton
    tar xzf fontsource-anton-*.tgz
    cp package/files/anton-latin-400-normal.woff anton.woff
    rm -rf package fontsource-anton-*.tgz

Depois:

    python3 build.py
    ./mix.sh

Resultado: `short_783hz_narrado.mp4`.
