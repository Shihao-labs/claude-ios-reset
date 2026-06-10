# Claude iOS Reset

一键清理 Claude iOS/iPadOS App 残留旧 session，解决 "Something went wrong" 无法回到登录页的问题。

## 问题场景

- Claude iOS App 一直显示 "Something went wrong / Try again"
- 删除重装、清数据后仍然无法回到登录页
- 旧账号被冻结，App 还在使用旧 session，导致新账号也没法登录

## 解决思路

不是反复重装 App，而是让 Claude App 识别旧 session 已经过期，从而回到登录页。

使用 Charles HTTP 代理拦截 Claude 的账号接口请求，注入 `Set-Cookie` 让旧 session 过期，并返回 `session_expired` 错误，触发 App 跳回登录页。

## 快速开始

### 一键安装（macOS）

```bash
curl -fsSL https://raw.githubusercontent.com/YOUR_USERNAME/claude-ios-reset/main/install.sh | bash
```

### 使用

```bash
# 启动交互式指导
claude-ios-reset

# 或直接运行
python -m claude_ios_reset
```

## 手动步骤

如果你不想用脚本，也可以按照 [详细教程](docs/tutorial.md) 手动操作。

## 系统要求

- macOS 10.15+ 或 Windows 10+
- Python 3.8+（脚本方式）
- Charles Proxy（免费试用或购买）
- iPhone/iPad 与电脑在同一 Wi-Fi

## 功能特性

- ✅ 自动检测 Charles 安装和运行状态
- ✅ 自动获取本机局域网 IP
- ✅ 自动配置 Charles ACL、SSL Proxying、Rewrite 规则
- ✅ 交互式步骤指导（iPhone/iPad 操作）
- ✅ 支持 iPhone 和 iPad
- ✅ 零第三方依赖

## 项目结构

```
claude-ios-reset/
├── src/
│   ├── __init__.py
│   ├── charles_utils.py      # Charles 配置自动化
│   └── guide.py              # 交互式指导
├── skills/
│   └── claude-ios-reset.md   # AI Skill Prompt
├── docs/
│   └── tutorial.md           # 详细图文教程
├── install.sh                # 一键安装脚本
├── setup.py                  # Python 包配置
└── README.md                 # 本文件
```

## 作为 AI Skill 使用

将 [skills/claude-ios-reset.md](skills/claude-ios-reset.md) 的内容作为 system prompt 添加到你的 AI 助手配置中：

### Claude Code

```bash
# 添加到 ~/.claude/skills/
cp skills/claude-ios-reset.md ~/.claude/skills/
```

### Codex

```bash
# 添加到 ~/.codex/skills/
cp skills/claude-ios-reset.md ~/.codex/skills/
```

### Kimi Code

在 Kimi Code 设置中导入 skill 文件。

## 安全与隐私

- 🔒 不收集任何用户个人信息
- 🔒 不访问 Claude 账号数据
- 🔒 仅修改本地 Charles 配置
- 🔒 所有操作在本地完成，不连接外部服务器

## 免责声明

本工具仅用于清理用户自己设备上残留的旧登录态，让 Claude App 回到登录页。

它不能：
- ❌ 解冻被冻结的 Claude 账号
- ❌ 绕过 Claude 的风控或地区限制
- ❌ 用于任何非法目的

账号被冻结仍需通过官方渠道申诉。

## 开源协议

MIT License

## 贡献

欢迎提交 Issue 和 PR！

## 致谢

- [Charles Proxy](https://www.charlesproxy.com/) - HTTP/HTTPS 调试代理工具
