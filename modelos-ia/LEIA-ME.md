# Modelos de IA usados pela skill (rodam no próprio Claude do aluno)

- `ggml-base.bin` — Whisper base (OpenAI, licença MIT), formato whisper.cpp: transcrição com tempo de cada palavra (legendas e cortes pela fala).
- `u2net_human_seg.onnx` — U²-Net human segmentation (licença Apache-2.0, via rembg): recorte da pessoa.
- `isnet-general-use.onnx` — IS-Net (licença Apache-2.0, via rembg): reforço do recorte em roupa clara sobre fundo claro.

Os arquivos estão divididos em partes (`.part0`, `.part1`...) porque o GitHub aceita no máximo 100 MB por arquivo.
A skill junta as partes e confere o `SHA256SUMS` sozinha (`lib/ia.py`).
- `face_landmarker.task` — MediaPipe Face Landmarker (Google, licença Apache-2.0): malha 3D do rosto com 478 pontos.
- `depth_anything_v2_vits.onnx` — Depth Anything V2 Small (licença Apache-2.0): profundidade da foto (foto 3D / paralaxe).
- `rvm_mobilenetv3_fp32.onnx` — Robust Video Matting (licença GPL-3.0): recorte da pessoa em vídeo, estável quadro a quadro.
- `realesr-general-x4v3.onnx` — Real-ESRGAN general x4 v3 (Xintao Wang, licença BSD-3): melhora/aumenta foto escura ou granulada.
- `sam_vit_b-encoder-quant.onnx` + `sam_vit_b-decoder-quant.onnx` — Segment Anything ViT-B (Meta, licença Apache-2.0): recorte dente a dente.
- `ggml-small.bin` — Whisper small (OpenAI, MIT): transcrição mais precisa (mais lenta que a base).
- `pyannote-segmentation-3-0.onnx` (MIT) + `3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx` (Apache-2.0): quem está falando (dentista x paciente).
- `rnnoise-sh.rnnn` — RNNoise (BSD): tira ruído da voz (filtro arnndn do ffmpeg).
- `hand_landmarker.task` — MediaPipe Hand Landmarker (Google, Apache-2.0): 21 pontos de cada mão (efeitos que saem da mão).
- `hair_segmenter.tflite` — MediaPipe Hair Segmenter (Google, Apache-2.0): recorte fino do cabelo.
