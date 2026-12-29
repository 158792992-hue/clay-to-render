# 通过 Codex 使用 LibTV 出图

2026 年 12 月验证可用。工具和模型会变，用前先回读当前参数。

## 接入（只需一次）

```bash
codex mcp add libtv --url https://mcp.liblib.tv/mcp
```

命令会打开浏览器，由用户自己登录并授权。不需要密钥，也不要替用户填账号密码。

## 查询（不花积分）

让 Codex 依次调用 `doctor`、`search_models`（nodeType=image）、`get_model`。当时的情况：

- `lib-image-2.6-s`（Pro）和 `lib-image-2.6-a`（Fast）
- resolution：1K / 2K / 4K；quality：low 到 max；ratio 含 16:9
- 工具查不到积分余额和单价，请用户在 LibTV 界面里看
- 1 张白模加 4 张参考图，共 5 张输入图，可以正常接上

## 出图步骤

1. `list_projects` 找项目，没有再 `create_project`。项目名不带客户名称。
2. 每张输入图：`upload_ticket` → HTTP PUT 上传 → `upload_complete` → `upload_media`。
3. `create_node`：nodeType=image，left 按顺序接输入图节点，count=1，先用 run=false。
4. `read_node` 核对连线数量和顺序。接不全就停下，不要硬跑。
5. 运行一次，用 `task_status` 等结果，再用 `read_node` 取原图地址并下载。

上传要联网，运行 Codex 时加：

```bash
codex exec -s workspace-write -c sandbox_workspace_write.network_access=true --skip-git-repo-check -C 工作文件夹 - < 任务单.txt
```

## 任务单里要写死的几条

- 总共允许提交几次生成，每张 count=1。
- 失败、超时或结果不明时，用原 task_id 或 idempotencyKey 回读，不换键重提，不换模型。
- 积分不足就停，不充值。
- 只上传列出的文件，不删改其他项目。
- 记录里不写签名网址、令牌、手机号和邮箱。
