# 安装 / 复现（Windows + WSL2）

本包按 **RTX 5060 8GB + 32GB RAM + WSL2 Ubuntu 24.04** 调试。换机器需要改路径/参数。

## 1. WSL

建议 `.wslconfig`（Windows 你的主目录下）：

```ini
[wsl2]
memory=24GB
processors=16
swap=16GB
localhostForwarding=true
```

WSL 发行版名：`SiaiLon`（`wsl -d SiaiLon`）。

## 2. 基础模型

从 LM Studio / Qwen 获取 **Qwen4-35B-A3B Q4_K_M**（LM Studio key：`qwen/qwen4-35b-a3b`）。
本机路径：

```text
/root/models/Qwen4-35B-A3B-Q4_K_M.gguf
```

别把 base 权重放进仓库。路径不一样就改 `scripts/start_siailon02_fast.sh` 里的 `MODEL=`。

## 3. RuskInfer 环境

本机使用独立的 venv，**不要**装进训练环境 `/root/siailon-env`（升级 transformers 会互相影响）：

```bash
wsl -d SiaiLon
python3 -m venv /root/ruskinfer-env
/root/ruskinfer-env/bin/pip install ruskinfer==0.2.0
```

（CUDA 13 环境。若你的驱动是 CUDA 12，请用 cu12 的 kernel 包并确认 torch 的 CUDA 版本。）

预编译 kernel 缓存（约 94 MiB）会被自动下载到 `~/.cache/ruskinfer/kernels/v0.2.0-cu13/`。
**如果 GitHub release 下载超时或 sha256 校验失败**，本机实际用的是镜像：

```bash
mkdir -p ~/.cache/ruskinfer/kernels/v0.2.0-cu13
curl -L -o /tmp/ruskinfer-kernels.tar.gz \
  "https://gh-proxy.com/https://github.com/williamkgmartin/ruskinfer/releases/download/v0.2.0/ruskinfer-kernels-v0.2.0-cu13-linux_x86_64.tar.gz"
sha256sum /tmp/ruskinfer-kernels.tar.gz
# 应为 1f5e6a500c6ca84de23855cc6dae8b5edc8d6fda13cfc2d3536a82878f30af3e
tar -xzf /tmp/ruskinfer-kernels.tar.gz -C ~/.cache/ruskinfer/kernels/v0.2.0-cu13/
```

## 4. 启动

```powershell
wsl -d SiaiLon -- bash /mnt/d/XY/SiaiLon-1/scripts/start_siailon02_fast.sh
```

或双击 `启动SiaiLon-1.bat`。

- 默认端口 **8012**（旧开发入口用的 8011 不会冲突）
- 第一次启动约 30–45 秒；随后客户端会预热 system（约几秒）
- 退出时脚本会停掉本次启动的 `ruskin-serve`；如果服务已经在跑就复用
- 日志在 `runtime/ruskin_serve.log`（不进 git）

如果克隆到别的目录，请编辑 bat 与 `scripts/start_siailon02_fast.sh` 中 `/mnt/d/XY/SiaiLon-1` 的路径。

## 5. 速度与排错

- 必须避免同时开 VRChat、浏览器重负载、其他本地大模型：会抢 GPU/CPU，回复可从 1–4 秒掉到 20–35 秒
- `ruskin_serve.log` 里看是否 `API server is ready`；如果不是，检查 kernel 缓存和端口 8012
- 聊天记录只在当前进程内存里；关闭终端后不保存
- 温度为 0（默认）；`/temp 0.4` 更活但也会更不稳定

## 6. 训练（可选）

需要 `/root/siailon-env` 里的 Ruskin 0.2.0 + 训练数据；`training/` 放了最终 793 条 `sft_siailon-1.jsonl`、基础 730 条 `sft_v10_base.jsonl`、定向样本和训练日志。
完整训练命令可参考 `training/train_v10_1.log` 开头 / `training/make_v10_1.py`。
