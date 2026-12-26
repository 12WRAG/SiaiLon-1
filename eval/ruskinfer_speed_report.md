# RuskInfer 提速与 v10 快速入口（2026-12-26 晚）

## 结论

**速度问题解决了。** 之前 WSL 里用 ruskin 的 Python 逐 token 循环，34 条 unseen 跑 59.8 分钟（平均 105.6 秒/条）；同一批 v10 换 RuskInfer HTTP，**40 条 3.4 分钟，平均 5.04 秒/条，最慢 13.95 秒**。

## 安装/服务

- RuskInfer 装在独立 venv：`/root/ruskinfer-env`（`ruskinfer 0.2.0`，CUDA 13；不动原来的 `/root/siailon-env`）
- 预编译 cu13 kernel 缓存：`/root/.cache/ruskinfer/kernels/v0.2.0-cu13`
  - GitHub release 直连在 WSL 里超时/损坏，后经 `gh-proxy.com` 镜像下载 94.3 MiB，sha256 核对通过
- 启动命令：`ruskin-serve /root/models/Qwen4-35B-A3B-Q4_K_M.gguf --lora smoke_v10=runs/smoke_v10/adapter.gguf --preset fast --host 127.0.0.1 --port 8011 --max-seq-len 4096`
- 必须带 `reasoning_effort: "off"`，否则默认 reasoning=high，会先花很多 token 思考

## 速度数字

| 项目 | 旧 WSL 本地 loop | RuskInfer（temp 0） |
|---|---|---|
| 短回复（你好/爱情/天空/日记） | 14–26s | **2.8–5.0s** |
| 判断质数代码（106 tok） | 约 2–3 分钟 | **15.36s** |
| 秋天短文（178 tok） | 5–7 分钟 | **14.8s** |
| 40 条 unseen 总时间 | 未全跑；34 条 59.8 min | **3.4 min（均 5.04s，max 13.95s）** |
| 冷启动到退出（2 轮） | 20–30s 加载 + 每轮 15–25s | 约 **65 秒**（服务启动 + 预热 17.7s + 3.6s + 4.9s） |

## 质量对照（temp 0，40 条 unseen）

结果：`unseen_v10_ruskinfer_t0.jsonl` / `.txt`

- 大致 **35/40 可用**（与 WSL 本地 greedy 的 34/40 接近）
- 变好的：u07 不再出现 `*动作*` 旁白；u25 失眠现在给了「放下手机、闭眼歇着」的实际建议；u01/u03 等开放题更自然；9 条「...」开头降到 4 条（且客户端会去掉前导「...」）
- 仍有问题：
  - u15 猫晒太阳：仍错误地说猫皮肤能合成维D（还带 markdown 加粗）
  - u19 量子纠缠：「测一个，另一个瞬间跟着变」仍不够严谨
  - u20 起名：还是把「元」当成名字，还带 markdown 加粗
  - u30 算术：开头说「1个半」，后面又算成 2.5，仍自相矛盾
  - u18 计算机语言：内容正常但到 180 token 被截断（`finish=length`），不是知识错误
- **温度敏感**：temp 0 时矛盾题通过（「……你刚才不是说从来不喝吗？」）；temp 0.2/0.4 时反而接成「好喝就行」。temp 0.4 时猫晒太阳回答变成很自然的「不太确定，可能只是舒服」，但矛盾题挂掉。所以快速入口默认 **temp=0**，另开放 `/temp 0.4` 可试。

## 新的快速入口

- `启动SiaiLon-0.2.bat` → `start_siailon02_fast.sh`
  - 检查 http://127.0.0.1:8011；没启动就起 RuskInfer（约 30–45s）
  - `siailon02_chat_fast.py` 先预热真实 system（约 18s），之后每轮 3–5s
  - `/new`、`/now`、`/temp`、`/help`、`/exit`
  - 退出时停掉本次启动的服务（下次双击重新加载）
- 旧慢入口 `siailon02_chat.py` 保留，可作 fallback
- 实测日志：`fast_chat_test.log`（冷启动 65s，你好 3.6s / 爱情 4.9s）
- 基准：`ruskinfer_bench.json`、`ruskinfer_regress.json`、`ruskinfer_temp_grid.json`
