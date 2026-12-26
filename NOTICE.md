# Notices & Attribution

## Base model

- **Qwen4-35B-A3B** (`qwen/qwen4-35b-a3b`, Q4_K_M GGUF, architecture `qwen4exp`)
- Publisher: Qwen
- **Base weights are NOT included in this repository.** Obtain them from their official source / LM Studio and follow the Qwen4 model license and model card.
- SiaiLon-1 is a LoRA adapter trained on top of Qwen4-35B-A3B; this project is not affiliated with or endorsed by Qwen.

## Training & inference tools

- **Ruskin** — QLoRA trainer for GGUF MoE models: https://github.com/williamkgmartin/ruskin
- **RuskInfer** — low-VRAM MoE inference server with GGUF LoRA support: https://github.com/williamkgmartin/ruskinfer
- **LM Studio** — used to obtain the base Qwen4 model; hosting/UI platform.
- Python, PyTorch, Triton and their dependencies keep their own licenses.

## Data & persona

- Persona /校准样本 were written for this project.
- General-dialogue rows were generated locally from the Qwen4 base model with a short SiaiLon system prompt, then filtered and mixed with persona data; they are synthetic, not human-user data.
- SiaiLon is a fictional character/persona; no real-person likeness or private data is included.

## License scope

- Code and documentation in this repository: MIT (see `LICENSE`).
- LoRA adapter weights and training data: provided for study/personal use; **you must also comply with the Qwen4 base-model license** when using or redistributing them.
- No warranty; outputs may be inaccurate.
