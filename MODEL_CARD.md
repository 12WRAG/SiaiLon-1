# SiaiLon-1 — Model Card

- **Release**: SiaiLon 0.2-alpha（2026-12-26）
- **Model name**: `siailon-1` / SiaiLon-1
- **Type**: LoRA adapter for a quantized MoE LLM（不是完整模型，也不是从零训练）
- **Base**: Qwen4-35B-A3B, Q4_K_M（LM Studio key `qwen/qwen4-35b-a3b`, architecture `qwen4exp`）
- **Adapter**: rank 8, alpha 16, 222 tensors, f32, **35.2 MiB**
- **System prompt**: `system/siailon-1.system.md`
- **Serving**: RuskInfer 0.2.0, `--preset fast`, context 4096, `reasoning_effort: off`
- **Language**: 中文为主
- **License**: 代码/文档 MIT；adapter 与数据随仓库提供，使用请遵守 Qwen4 基础模型许可（见 `NOTICE.md`）

## 它是什么

SiaiLon-1 是一个**中文、内向、说话轻软的人设模型**：住在这台电脑里的 SiaiLon（简称 SL）。
它在 Qwen4-35B-A3B 上叠加 LoRA 适配器，学习人设语气、对话边界、写作/代码交付，以及少量纠错规则。

**不是**：通用最强助手；不是完整 GGUF；没有联网、工具调用、图像输入或跨运行长期记忆。

## 训练数据

v10.1 = **793 条**，训练时均值约 59 token/条：

| 部分 | 数量 | 说明 |
|---|---:|---|
| 通用对话 | 466 | 用 Qwen4 base + 短人设 system 生成、过滤后的日常问答（SiaiLon 口吻） |
| 人设/技能 | 264 | 亲写校准的问候、短句、情绪、记忆、上下文、防编造、日期、代码、写作等 |
| 定向纠错 | 63 | 猫/维D 8、量子纠缠 7、起名歧义 8、算术 30、面试/时间/失眠 10 |

数据里的私人设定、外貌/旧记忆已清除；所有公开文件做过敏感词扫描。

## 训练过程（摘要）

1. **v10**：从 base Qwen4 开始，3 epochs，rank 8 / alpha 16，8 steps，loss 4.10 → 3.21
2. **v10.1**：从 v10 adapter 续训，+63 条定向样本，2 epochs，6 steps，loss 3.59 → 2.77
3. 短 system 最后又加了若干规则/事实（算术先列式、猫是恒温动物、量子不能超光速传信、月相、指代不清先问、不要动作旁白/加粗等）

工具：Ruskin 0.2.0（GPU 8GB 笔记本 + WSL2，QLoRA）；训练 adapter 导出为 `adapter/siailon-1.adapter.gguf`。

## 评测

**不是正式 benchmark；样本量小，只用于回归。**

- **40 条 unseen**（`eval/unseen_v10_1_final3.*`）：40 条内容均可用；旧硬点 u15 猫维D、u19 量子、u20 起名、u30 算术都修好。
  - 小毛病：个别回答偏平/偏长、仍有少数以「...」开头（客户端会去掉）
- **25 条新 heldout**（`eval/heldout_v10_1_final3.*`）：24/25；h02 的「猫是变温动物」后来在 system 补「恒温动物」后单测修好
- **12 轮多轮 + 锚点日期**（`eval/fast_chat_v10_1_multiturn.log`）：记忆、防编造、矛盾、日期、主人、边界通过
- **未通过**：多轮话题切换串台——面试后下一句问咖啡，会接「面试加油」或「用冷水洗把脸」

## 局限

1. **多轮上下文会串台**（已知，未修；v10.2 尝试失败未采用）
2. 知识/算术/事实不保证：训练样本很小，事实题可能出错；不确定的题应让它说不知道
3. 语境长度 4096；客户端按字符预算裁剪旧历史（约 1800 字符）
4. 默认 temp=0；对温度敏感（temp 0.2/0.4 时矛盾题可能答错；temp 0.7 时猫的回答会更自然）
5. 没有工具、联网、代码执行和跨进程记忆
6. 速度依赖 RuskInfer 与机器空载；开着 VRChat 等 GPU/CPU 重负载时会慢 5–10 倍
7. 偶尔会给出 markdown 加粗/列表或「...」开头，客户端会做轻度清理，但不保证全部去掉

## 适用 / 不适用

- 适合：本地中文聊天、陪伴、轻量写作/代码草稿；个人电脑上的娱乐与实验
- 不适合：医疗/法律/财务等需要准确性的事务，紧急情况，或任何必须完全可靠的事实查询

## 致谢

Qwen4-35B-A3B（Qwen）、Ruskin、RuskInfer（williamkgmartin）、LM Studio、以及所有被参考的公开工具。
