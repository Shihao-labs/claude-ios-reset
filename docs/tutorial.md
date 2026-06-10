# Claude iOS Session 清理详细教程

> 适用场景：Claude iOS App 一直显示 Something went wrong / Try again，删除重装、清数据后仍然无法回到登录页。

## 重要说明

这个教程只用于清理你自己 iPhone/iPad 上残留的旧登录态，**不是解封账号**，也不是绕过 Claude 风控或地区限制。账号被冻结仍然需要走官方申诉。

## 背景和思路

遇到 Claude iOS 一直卡在 "Something went wrong / Try again" 时，重装 App 不一定有效。

常见情况是：旧账号被冻结后，设备上的 Claude 还保留了旧 session。App 启动后继续请求账号接口，但服务端拒绝旧 session，App 又没有正常跳回登录页。

**解决思路**：让 Claude App 识别旧 session 已经过期，从而回到登录页。

## 工具准备

- 一台电脑（Mac 或 Windows）
- [Charles Proxy](https://www.charlesproxy.com/)（HTTP/HTTPS 调试代理）
- iPhone/iPad 和电脑连接同一个 Wi-Fi
- iPhone/iPad 上关闭 VPN/代理工具

## 步骤一：Charles 基础配置

### 1.1 打开 Charles

确认 Charles 右下角是 **Recording** 状态。

查看代理端口：**Proxy > Proxy Settings**，确认 HTTP Proxy 端口（默认 8888）。

### 1.2 找到电脑局域网 IP

**Mac**:
```bash
ipconfig getifaddr en0
```

**Windows**:
```cmd
ipconfig
```
找到当前 Wi-Fi 网卡的 IPv4 Address。

## 步骤二：iPhone/iPad 配置代理

**Settings > Wi-Fi > 当前 Wi-Fi > Configure Proxy > Manual**

填写：
- **Server**: 电脑的局域网 IP
- **Port**: 8888

保存。

### 允许设备连接

Charles 可能会弹出允许连接提示，点击 **Allow**。

如果没有弹窗，或底部出现 `Denying access from address not on ACL`，手动添加设备 IP：

**Proxy > Access Control Settings > Add**，填写设备 IP。

## 步骤三：安装 Charles 证书

### 3.1 下载证书

在设备 Safari 中打开：
```
http://chls.pro/ssl
```

下载 Charles 证书描述文件。

### 3.2 安装证书

**Settings > General > VPN & Device Management**

安装 Charles 证书。

### 3.3 信任证书

**Settings > General > About > Certificate Trust Settings**

开启 Charles 证书的 **完全信任**。

⚠️ **注意**：安装和信任是两步，都必须完成。

## 步骤四：开启 SSL Proxying

**Proxy > SSL Proxying Settings**

- 勾选 **Enable SSL Proxying**
- 添加以下域名：
  - Host: `claude.ai`, Port: `443`
  - Host: `*.anthropic.com`, Port: `443`

清空 Charles 记录（垃圾桶图标），然后打开 Claude App 测试是否能抓到请求。

## 步骤五：配置 Rewrite 规则

### 5.1 打开 Rewrite

**Tools > Rewrite**

- 勾选 **Enable Rewrite**
- 点击 **Add**，Name: `Claude clear session`

### 5.2 添加 Location

| Protocol | Host | Port | Path |
|----------|------|------|------|
| https | claude.ai | 443 | /api/account* |
| https | a-api.anthropic.com | 443 | （留空） |

### 5.3 添加 Rules

**Rule 1: 清除 sessionKey**
- Type: **Add Header**
- Where: **Response**
- New Name: `Set-Cookie`
- New Value: `sessionKey=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax`

**Rule 2: 清除 routingHint**
- Type: **Add Header**
- Where: **Response**
- New Name: `Set-Cookie`
- New Value: `routingHint=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax`

**Rule 3: 改响应状态码**
- Type: **Response Status**
- Where: **Response**
- New Value: `401 Unauthorized`

**Rule 4: 改响应体**
- Type: **Body**
- Where: **Response**
- New Value: `{"type":"error","error":{"type":"session_expired","message":"Session expired"}}`

## 步骤六：验证

1. 保存 Rewrite 设置
2. 清空 Charles 记录
3. 彻底划掉设备上的 Claude App
4. 重新打开 Claude

**成功标志**：
- Charles 出现 `claude.ai > api > account?`
- Claude App 回到登录页（显示 Continue with Google/Apple/Email）

## 步骤七：成功后清理

立即执行：

1. **Charles**: Tools > Rewrite > 取消 Enable Rewrite
2. **Charles**: Proxy > SSL Proxying Settings > 取消 Enable SSL Proxying
3. **设备**: Wi-Fi 代理改回 Off
4. **设备**: Settings > General > VPN & Device Management > 删除 Charles 描述文件
5. **设备**: Settings > General > About > Certificate Trust Settings > 关闭 Charles 证书信任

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

## 安全提醒

Charles 证书被信任时可以解密 HTTPS 流量，**只适合临时排查，完成后必须关闭**。

## 免责声明

本教程仅用于清理你自己设备上残留的旧登录态。不能解冻账号，不能绕过风控，不能用于非法目的。
