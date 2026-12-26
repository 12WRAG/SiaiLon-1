# 发布状态：GitHub / LM Studio Hub

## 现在（2026-12-26 晚）

- **本地包**：已生成在 `D:\XY\SiaiLon-1`（这就是建议的发布根目录）。
- **GitHub**：已登录（`12WRAG`）并发布：https://github.com/12WRAG/SiaiLon-1
  - 35.2MB 的 adapter 小于 GitHub 单文件 100MB 限制，直接 git 提交，不需要 LFS。
- **LM Studio Hub 说明页**：已上线（public，revision 1）：https://lmstudio.ai/wrag/siailon-1
  - 标题：SiaiLon-1 — 说明页（metadata only），明确写着“不能直接加载、不含 SiaiLon 权重”。
  - `lms` 登录账号：`wrag`；`lms push`（Beta）支持 model.yaml。
- **LM Studio Hub 不能直接把这个 LoRA 当可运行模型上架**：
  - `lms push` 支持 plugin / preset / **model.yaml** 项目；
  - 我们 clone 了 `qwen/qwen4-35b-a3b` 的 model.yaml：它只描述元数据与 base sources（HF 的 GGUF/MLX 仓库），**不包含 LoRA adapter 权重**；
  - `lms load --help` 没有 `--lora` 参数；
  - LM Studio Hub 的 model.yaml 是 metadata-only，不是文件上传/运行 LoRA 的通道。
  - 所以现在最多能发一个 metadata 项目页/预设，但大家仍不能用 LM Studio 加载我们的 adapter，容易误导；**不建议作为“可运行模型”上传**。

## 还想上 LM Studio 的话

只有两条路：

1. **合盘成完整 GGUF**（base + adapter 合并，约 37GB）再上传/用 LM Studio 加载
   - 还没做，也没验证过；需要确认 qwen4exp 合盘工具链与 Qwen4 许可；
   - 体积大（37GB），下载/上传成本高；
   - 这是后续实验项，不属于 0.2-alpha 的当前本地包。
2. LM Studio Hub 只放 **model card/预设**（说明需 RuskInfer 才能用），实际权重放 GitHub；不推荐，大家会以为能直接 load。

## 推荐发布顺序

1. 先把 `D:\XY\SiaiLon-1` 压成 zip / 备份（本地包）
2. GitHub：push 该目录；release 里附 zip 与 `siailon-1.adapter.gguf`
3. 可选 Hugging Face：adapter-only 模型更适合 HF（`ruskin push` 也支持）
4. LM Studio：等合盘验证后再上；当前只放链接/说明，不上架假模型

## 当前包的可发布内容

- `README.md`、`MODEL_CARD.md`、`CHANGELOG.md`、`LICENSE`（MIT）、`NOTICE.md`
- `adapter/siailon-1.adapter.gguf`、`system/siailon-1.system.md`
- `scripts/start_siailon02_fast.sh`、`scripts/siailon02_chat_fast.py`、`scripts/eval_unseen_ruskinfer.py`
- `eval/`（40 unseen、25 heldout、测速、多轮、重启检查）
- `training/`（793 条数据、定向样本、基础 730 条、训练日志）

未上传：base 权重、RuskInfer 的 94MB kernel 包、旧实验 adapter（v3–v10.2）。
