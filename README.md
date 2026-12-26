# SiaiLon-1

**SiaiLon-1** 是 SiaiLon 的人设 LoRA 模型（发布标签：**SiaiLon 0.2-alpha**，2026-12-26）。

**GitHub**: https://github.com/12WRAG/SiaiLon-1  
**LM Studio Hub 说明页**: https://lmstudio.ai/wrag/siailon-1

> 基于 **Qwen4-35B-A3B（Q4_K_M）**，使用 [Ruskin](https://github.com/williamkgmartin/ruskin) 在本机做 QLoRA，  
> 用 [RuskInfer](https://github.com/williamkgmartin/ruskinfer) 推理。

**不是从零训练，也不是完整模型包。** 仓库包含 35.2 MiB 的 LoRA adapter、短 system、启动脚本和评测记录；基础 Qwen4 权重不在此包中，需要自己从 LM Studio / Qwen 获取。

---

## 快速开始（这台机器）

1. 确认 WSL 发行版 `SiaiLon` 已经装好环境（见 [docs/INSTALL.md](docs/INSTALL.md)）
2. 双击 **`启动SiaiLon-1.bat`**
3. 等 30–45 秒启动 + 预热，然后直接输入

```text
你：你好。
SiaiLon：你...你好。
```

聊天命令：

| 命令 | 作用 |
|---|---|
| `/new`、`/reset` | 开新对话 |
| `/now 2026-12-26 20:30` | 临时注入日期；`/now` 清除 |
| `/temp 0.4` | 改采样温度（默认 **0**） |
| `/help` | 看帮助 |
| `/exit` | 退出（会停掉本次启动的推理服务） |

> 默认不注入日期：不知道就会问。
> 不要同时开 VRChat 等占 GPU/CPU 的程序，会让回复从几秒变成 20–35 秒。

---

## 包里有什么

```text
SiaiLon-1/
  README.md                  本文件
  MODEL_CARD.md              模型卡：数据、训练、评测、局限
  CHANGELOG.md               版本记录
  NOTICE.md                  Qwen4 / Ruskin / RuskInfer 归属
  LICENSE                    代码 MIT
  启动SiaiLon-1.bat          本地入口
  adapter/
    siailon-1.adapter.gguf   35.2 MiB LoRA adapter（v10.1）
    args.json / log.jsonl    训练参数与逐步日志
  system/
    siailon-1.system.md      短 system prompt（3.5 KB）
  scripts/
    start_siailon02_fast.sh  RuskInfer 启动 + 预热 + 退出清理
    siailon02_chat_fast.py   终端聊天客户端
    eval_unseen_ruskinfer.py 复现 40/25 评测用
  eval/                      评测与测速结果
  training/                  793 条训练数据、定向样本、训练日志
  docs/
    INSTALL.md               换机器/重装环境
    KNOWN_ISSUES.md          已知问题
    PUBLISHING.md            GitHub / LM Studio 发布状态
```

---

## 这次发布做到了什么

- 从 base Qwen4 重新做 **v10**：730 条 = 466 条通用（用 base + 短 system 生成，SiaiLon 口吻）+ 264 条人设/技能
- 再做 **v10.1** 定向小修：+63 条（猫维D、量子、起名歧义、算术、面试/时间/失眠），共 **793 条**
- 修掉了 v9 的“复读机”问题：开放题能正常答，不再是关键词接模板
- 修掉了 4 个已知硬点：**u15 猫维D、u19 量子纠缠、u20 起名歧义、u30 算术**
- 用 system 补了「猫是恒温动物」，h02 的「变温动物」错话也修了
- 速度：RuskInfer 下短回复约 **1.3–2.4 秒**；40 条 unseen 约 **2.1 分钟**

**评测**（详细见 `eval/`）：

- 原 40 条 unseen：4 个旧硬点全部修好；仍有少量风格小毛病
- 25 条新 heldout：24/25（h02 后经 system 修正补测通过）
- 12 轮多轮 + 锚点日期：记忆、矛盾、防编造、日期、主人、边界通过
- **已知未修：多轮换话题时会串台**（面试→下一句咖啡会接「面试加油」）

---

## 已知问题

见 [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md)。最重要的两条：

1. **多轮话题切换串台**：面试/赶时间的上下文会污染下一轮；`v10.2` 尝试修复但出现更严重回退，未采用。
2. **重启后若开着 VRChat，速度会从几秒掉到 20–35 秒**（VRChat 占 170% CPU / 5 GB 内存 / GPU）。

---

## 命名

- **模型名**：SiaiLon-1（`siailon-1`）
- **发布标签**：SiaiLon 0.2-alpha
- 旧的 `D:\XY\SiaiLon-0.2` 是开发历史目录，不应再作为发布入口。

## 许可

- 本仓库的代码/文档：**MIT**（见 LICENSE）
- LoRA adapter 与训练数据：随仓库提供，**使用和再分发请同时遵守基础模型 Qwen4 的许可与模型卡**；详见 [NOTICE.md](NOTICE.md)
- 本包**不包含** Qwen4 基础权重。

## 发布状态

本地包已完成；GitHub / LM Studio 的可行方案和限制见 [docs/PUBLISHING.md](docs/PUBLISHING.md)。
