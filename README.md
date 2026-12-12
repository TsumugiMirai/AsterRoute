# AsterRoute

Windows 上的 Clash Verge Rev 订阅脚本扩展。保留原订阅脚本，在已有规则前加入三个独立策略组。仅处理进入 Mihomo 的流量。

## 安装与回滚

需要 Python 3.10+、PyYAML（python -m pip install PyYAML）、Node.js 18+。适用已配置独立脚本和内联节点的订阅。请先关闭 AI 应用，避免切换过程中使用旧连接。

1. 在项目目录运行 `python manage.py check` 查看默认节点。默认取当前 Claude 组列表第一项，不读取实时选择。
2. 双击 Install.cmd，或运行 `python manage.py install --node "完整节点名"`。程序将原脚本备份到同目录 .aster.bak，再替换该订阅的脚本。不要单独粘贴 route.js，未设置固定节点时会拒绝 Claude。
3. 在 Verge 重新应用当前订阅或完全退出并重启 Verge。保持系统代理打开、规则模式、TUN 关闭。执行 `python manage.py status`，检查三个 Aster 组均已加载，Claude 组显示预期节点。
4. 重新打开各客户端，在 Verge 的「连接」中核对域名和策略链。用 ClaudeCode.cmd 启动 npm 版 Claude Code，它只为本次进程设置代理变量，并在系统代理关闭或本地端口不可用时停止。端口可用不代表策略已加载。
5. 回滚时在同一订阅下双击 Restore.cmd，再重新应用订阅。恢复会覆盖安装后对该脚本的手动修改，若有修改请先另存。切换订阅不会自动安装。

## 分流范围

| 策略组 | 匹配范围 | 默认行为 |
| --- | --- | --- |
| Aster Claude | Claude 桌面进程、服务域名、原 Claude 组的 IP 段规则 | 仅一个节点，节点缺失则 REJECT，拦截匹配到的 UDP |
| Aster ChatGPT | OpenAI 桌面包、Codex 进程、服务和文件域名 | 可单独选择代理 |
| Aster Gemini | Gemini 网页、API 和 Antigravity 进程 | 可单独选择代理 |

保留原脚本对 DNS、IPv6、节点和其他业务的设置。进程匹配会包含相应应用的其他请求。共享登录页、浏览器扩展、使用 node.exe 的其他工具和外部 MCP 服务可能走原订阅规则。不会把整个 Google、Cloudflare 或所有 Node 进程强制切到同一组。

系统代理无法拦截自行直连的程序、系统 DNS 或全部 UDP。固定节点名也无法保证服务商出口 IP 不变。需要全机强制隔离时不要依赖本项目。没有测试账号状态或服务商可用性。

## 验证

- `node test.js` 检查分流顺序、固定节点、异常和重复执行。
- `python integration.py "Mihomo 可执行文件完整路径"` 仅在安装前对已审阅、可信的当前订阅脚本使用。该测试会在 Node 中执行本地脚本，使用临时配置和虚构服务器，检查内核解析及备份恢复。Node vm 不构成安全沙箱。

参考 [Mihomo 规则](https://wiki.metacubex.one/config/rules/)、[OpenAI 网络说明](https://help.openai.com/en/articles/9247338)、[Net.Coffee 域名清单](https://ip.net.coffee/claude/site.html)及[配置讨论](https://ip.net.coffee/claude/claudecode.html)。
