# Modelos de IA usados pela skill (rodam no próprio Claude do aluno)

- `ggml-base.bin` — Whisper base (OpenAI, licença MIT), formato whisper.cpp: transcrição com tempo de cada palavra (legendas e cortes pela fala).
- `u2net_human_seg.onnx` — U²-Net human segmentation (licença Apache-2.0, via rembg): recorte da pessoa.
- `isnet-general-use.onnx` — IS-Net (licença Apache-2.0, via rembg): reforço do recorte em roupa clara sobre fundo claro.

Os arquivos estão divididos em partes (`.part0`, `.part1`...) porque o GitHub aceita no máximo 100 MB por arquivo.
A skill junta as partes e confere o `SHA256SUMS` sozinha (`lib/ia.py`).
