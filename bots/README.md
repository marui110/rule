# bot 编制档案与换机恢复

**用途**：换机后按此目录一键重建 8 bot 编制、skill 链、MCP 注册。规范源三层不变：清单在仓、隔离在安装层、聚焦在定义层（KB `memory/2026-11-19-角色Skill分流的分层标准.md`）。

**文件**
- `manifest.json`：8 bot 元数据（目录映射/agent/avatar/角色一句）
- `<名>/SOUL.md`：各 bot SOUL 快照（2026-12-06；此后线上若改 SOUL，改完回拷本目录）
- `credentials.md`：登录态/密钥位置清单（**只记位置，值严禁入库**）
- `../mcp/canonical.json`：MCP 注册唯一声明（与 ~/.claude.json 同步维护）

**恢复**：新机装好 Orca 并登录后 `bash scripts/restore-machine.sh --dry-run` 预览 → 去掉参数正式跑 → 按末尾人工清单补 sudo/登录/建卡。

**校验清单**：①`orca bot list` 八 bot 且 SOUL 首行正确 ②`python3 -c "import json;print(len(json.load(open('$HOME/.claude.json'))['mcpServers']))"` =5 ③`kb-retrieve.py "评测三纪律"` 命中 ④`skill/scripts/skill-audit.py` 漂移=0。

**作废条件**：Orca 更换 bot 目录结构或 `bot create` 参数面时，manifest 与恢复步骤需重估；SOUL 快照与线上漂移以线上为准并回拷。
