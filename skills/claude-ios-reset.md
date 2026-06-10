# Claude iOS Reset Skill

## 触发条件

当用户遇到以下情况时触发：
- Claude iOS/iPadOS App 显示 "Something went wrong" / "Try again"
- 删除重装 App 后仍无法回到登录页
- 旧账号被冻结，需要清理设备上的残留 session
- 需要在新设备上重置 Claude 登录状态

## 适用平台

- Claude Code
- Codex CLI
- Kimi Code
- 任何支持 system prompt 的 AI 编程助手

## 核心能力

1. **环境检测**：自动检测 Charles 安装状态、运行状态、本机 IP、代理端口
2. **自动配置**：自动修改 Charles 配置文件（ACL、SSL Proxying、Rewrite）
3. **交互指导**：无法自动化的步骤（手机操作）提供详细指导
4. **多设备支持**：支持 iPhone 和 iPad

## 使用方式

### 方式一：命令行工具（推荐）

```bash
# 安装
pip install claude-ios-reset

# 运行
claude-ios-reset
```

### 方式二：AI Skill

将本文件内容作为 system prompt 添加到 AI 助手配置中，用户描述问题后自动触发。

### 方式三：直接运行脚本

```bash
git clone https://github.com/YOUR_USERNAME/claude-ios-reset.git
cd claude-ios-reset
python src/guide.py
```

## 工作流程

```
用户描述问题
    ↓
检测环境（Charles 安装/运行状态、IP、端口）
    ↓
┌─────────────────────────────────────┐
│ Charles 未安装 → 提供下载链接         │
│ Charles 未运行 → 提示启动             │
│ Charles 已运行 → 继续                 │
└─────────────────────────────────────┘
    ↓
询问设备类型（iPhone/iPad）
    ↓
生成个性化操作指南
    ↓
┌─────────────────────────────────────┐
│ 可自动化的步骤：                      │
│ - 获取本机 IP                        │
│ - 配置 Charles ACL                   │
│ - 配置 SSL Proxying                  │
│ - 配置 Rewrite 规则                  │
│                                     │
│ 需用户手动操作：                      │
│ - iPhone/iPad Wi-Fi 代理设置         │
│ - 证书下载安装信任                   │
│ - 划掉 App 重新打开                  │
│ - 成功后清理                         │
└─────────────────────────────────────┘
    ↓
验证结果 → 成功/重试/排查
```

## 关键配置参数

### Charles Rewrite 规则

**Set Name**: `Claude clear session`

**Locations**:
- `https://claude.ai:443/api/account*`
- `https://a-api.anthropic.com:443`

**Rules**:

1. **清除 sessionKey**
   - Type: Add Header
   - Where: Response
   - New Name: `Set-Cookie`
   - New Value: `sessionKey=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax`

2. **清除 routingHint**
   - Type: Add Header
   - Where: Response
   - New Name: `Set-Cookie`
   - New Value: `routingHint=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax`

3. **改响应状态码**
   - Type: Response Status
   - Where: Response
   - New Value: `401 Unauthorized`

4. **改响应体**
   - Type: Body
   - Where: Response
   - New Value: `{"type":"error","error":{"type":"session_expired","message":"Session expired"}}`

### SSL Proxying 域名

- `claude.ai:443`
- `*.anthropic.com:443`

## 安全与隐私

- 不收集任何用户个人信息
- 不访问 Claude 账号数据
- 仅修改本地 Charles 配置
- 证书信任仅在临时排查期间开启，完成后必须关闭
- 所有操作在本地完成，不连接外部服务器

## 免责声明

本工具仅用于清理用户自己设备上残留的旧登录态，让 Claude App 回到登录页。

它不能：
- 解冻被冻结的 Claude 账号
- 绕过 Claude 的风控或地区限制
- 用于任何非法目的

账号被冻结仍需通过官方渠道申诉。

## 故障排查

### Charles 拒绝设备连接
- 检查 Access Control Settings 是否包含设备 IP
- 确认设备和电脑在同一 Wi-Fi
- 检查设备是否开启了 VPN

### 证书安装后仍显示 Encrypted
- 确认 SSL Proxying 已开启
- 确认域名已添加到 SSL Proxying 列表
- 确认证书已信任（不只是安装）

### 清 Cookie 后仍不跳登录页
- 确认 Rewrite 规则已启用
- 检查响应状态码是否为 401
- 尝试添加 session_expired 响应体规则

## 技术栈

- Python 3.8+
- 标准库（xml, subprocess, socket, pathlib）
- 无第三方依赖

## 开源协议

MIT License
