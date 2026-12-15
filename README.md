# AsterRoute

Windows 上的 Clash Verge Rev 订阅脚本扩展。ChatGPT 和 Gemini 共用一个可见的 `AsterRoute AI` 组。Claude 单独固定到安装时选定的节点。仅处理进入 Mihomo 的流量。

## 四节点联动

在项目目录创建 UTF-8 的 `nodes.local.json`，写入原 Claude 组中四个节点的完整名称，例如 `["默认节点","线路一","线路二","线路三"]`。第一项为默认节点。该文件不会提交到 Git。

1. 关闭 Claude，双击 `Follow.cmd`。已有单节点版本可直接升级，保留原始备份。首次安装或更改名单后，在 Verge 中重新应用当前订阅。
2. 保持窗口运行，检查输出的 AI 和 Claude 节点。选择名单内的节点时，Claude 跟随选择。选择其他节点时，Claude 回到第一项。完全匹配名称，测速超时不会触发切换，所需节点不可用且已从候选列表移除时使用 REJECT。
3. 程序约每秒读取一次内核选择，切换后等窗口确认再发起新连接。已有连接可能继续走旧节点。退出程序、重启电脑或显示 NOT SYNCED 时，联动暂停，内核可能保留上次选择。重启程序可再次同步。

优先使用 Verge 的本地命名管道。若无访问权限，可在 Verge 中启用仅监听 `127.0.0.1` 且设置密钥的外部控制器，再重新加载配置。程序不会自行开启控制器。联动仅调整 Aster Claude，原订阅 DNS 组不变。

## 固定模式安装与回滚

需要 Python 3.10+、PyYAML（python -m pip install PyYAML）、Node.js 18+。适用已配置独立脚本和内联节点的订阅。请先关闭 AI 应用，避免切换过程中使用旧连接。

1. 双击 Install.cmd，在当前 Claude 组的节点列表里输入编号，按回车确认。留空回车取消。也可以运行 `python manage.py install --node "完整节点名"`。只想检查可用 `python manage.py check --pick`。
2. 首次安装会在订阅脚本旁备份原文件为 .aster.bak。以后换固定节点时再次运行 Install.cmd，原始备份保持不变。若安装的是旧版，请先核对手动改动，再用 Restore.cmd 恢复并重载订阅后安装。
3. 在 Verge 重新应用当前订阅或完全退出并重启 Verge。保持系统代理打开、规则模式、TUN 关闭。执行 `python manage.py status`，检查 Installed 为 True、Aster Claude 显示预期节点、AsterRoute AI 的候选数大于零。这里读取的是生成的配置文件。
4. 重新打开各客户端，在 Verge 的「连接」中核对域名和策略链。用 ClaudeCode.cmd 启动 npm 版 Claude Code，它只为本次进程设置代理变量，并在系统代理关闭或本地端口不可用时停止。端口可用不代表策略已加载。
5. 回滚时在同一订阅下双击 Restore.cmd，再重新应用订阅。恢复会覆盖安装后对该脚本的手动修改，若有修改请先另存。切换订阅不会自动安装。

## 分流范围

| 策略组 | 匹配范围 | 默认行为 |
| --- | --- | --- |
| Aster Claude | Claude 桌面进程、服务域名、原 Claude 组的 IP 段规则 | 仅一个节点，节点缺失则 REJECT，拦截匹配到的 UDP |
| AsterRoute AI | ChatGPT、Codex、Gemini、Antigravity 和相关域名 | 共用一个选择，固定节点可用时排在首位，客户端可能记忆上次选择 |

原 Claude 组和 Aster Claude 组都标记为隐藏。原组保留给订阅中的 DNS 等引用，可能沿用独立的节点选择。切换 AsterRoute AI 不会修改 Claude 的固定节点。

保留原脚本对 DNS、IPv6、节点和其他业务的设置。进程匹配会包含相应应用的其他请求。共享登录页、浏览器扩展、使用 node.exe 的其他工具和外部 MCP 服务可能走原订阅规则。不会把整个 Google、Cloudflare 或所有 Node 进程强制切到同一组。

系统代理无法拦截自行直连的程序、系统 DNS 或全部 UDP。固定节点名也无法保证服务商出口 IP 不变。需要全机强制隔离时不要依赖本项目。没有测试账号状态或服务商可用性。

## 验证

- `node test.js` 检查分流顺序、固定节点、异常和重复执行。
- `python integration.py "Mihomo 可执行文件完整路径"` 仅在安装前对已审阅、可信的当前订阅脚本使用。该测试会在 Node 中执行本地脚本，使用临时配置和虚构服务器，检查内核解析及备份恢复。Node vm 不构成安全沙箱。

参考 [Mihomo 规则](https://wiki.metacubex.one/config/rules/)、[OpenAI 网络说明](https://help.openai.com/en/articles/9247338)、[Net.Coffee 域名清单](https://ip.net.coffee/claude/site.html)及[配置讨论](https://ip.net.coffee/claude/claudecode.html)。
