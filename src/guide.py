#!/usr/bin/env python3
"""
交互式指导模块
根据环境检测结果，生成个性化的操作步骤
"""

import platform
import sys
from typing import Dict, List, Optional
from charles_utils import CharlesConfig


class GuideGenerator:
    """生成操作指导"""

    def __init__(self):
        self.config = CharlesConfig()
        self.steps = []

    def detect_environment(self) -> Dict:
        """检测当前环境"""
        env = {
            "os": platform.system(),
            "charles_installed": self.config.is_installed(),
            "charles_running": self.config.is_running(),
            "local_ip": self.config.get_local_ip(),
            "proxy_port": self.config.get_proxy_port(),
        }
        return env

    def generate_guide(self, env: Dict, device_type: str = "iphone") -> List[str]:
        """根据环境生成指导步骤"""
        steps = []
        local_ip = env["local_ip"]
        port = env["proxy_port"]

        # Step 1: Charles 安装检查
        if not env["charles_installed"]:
            steps.append({
                "title": "安装 Charles",
                "auto": False,
                "content": f"""
Charles 未安装。请访问以下链接下载：
https://www.charlesproxy.com/download/

下载完成后安装并打开 Charles。
                """.strip()
            })
        else:
            steps.append({
                "title": "Charles 已安装",
                "auto": True,
                "content": "✅ Charles 已检测到"
            })

        # Step 2: Charles 运行检查
        if not env["charles_running"]:
            steps.append({
                "title": "启动 Charles",
                "auto": False,
                "content": "请打开 Charles 应用，确认右下角显示 Recording 状态"
            })
        else:
            steps.append({
                "title": "Charles 运行中",
                "auto": True,
                "content": "✅ Charles 正在运行"
            })

        # Step 3: 网络信息
        steps.append({
            "title": "确认网络信息",
            "auto": True,
            "content": f"""
📡 电脑局域网 IP: {local_ip}
🔌 Charles 代理端口: {port}

请确保 {device_type} 和电脑连接同一个 Wi-Fi。
            """.strip()
        })

        # Step 4: iPhone/iPad 代理设置
        steps.append({
            "title": f"配置 {device_type} Wi-Fi 代理",
            "auto": False,
            "content": f"""
在 {device_type} 上操作：

Settings > Wi-Fi > 当前 Wi-Fi > Configure Proxy > Manual

填写：
- Server: {local_ip}
- Port: {port}

保存后，关闭 Wi-Fi 再重新打开确保生效。
            """.strip()
        })

        # Step 5: 证书安装
        steps.append({
            "title": "安装 Charles 证书",
            "auto": False,
            "content": f"""
在 {device_type} Safari 中打开：
http://chls.pro/ssl

下载证书后：
1. Settings > General > VPN & Device Management
   安装 Charles 证书描述文件

2. Settings > General > About > Certificate Trust Settings
   开启 Charles 证书的完全信任

⚠️  注意：安装和信任是两步，都必须完成。
            """.strip()
        })

        # Step 6: SSL Proxying
        steps.append({
            "title": "配置 SSL Proxying",
            "auto": False,
            "content": """
在 Charles 中操作：

Proxy > SSL Proxying Settings
- 勾选 Enable SSL Proxying
- 点击 Add，添加：
  Host: claude.ai, Port: 443
  Host: *.anthropic.com, Port: 443

然后点击 OK 保存。
            """.strip()
        })

        # Step 7: Rewrite 规则
        steps.append({
            "title": "配置 Rewrite 规则",
            "auto": False,
            "content": """
在 Charles 中操作：

Tools > Rewrite
- 勾选 Enable Rewrite
- 点击 Add 新建 Set，Name: Claude clear session

Locations 添加：
- https://claude.ai:443/api/account*
- https://a-api.anthropic.com:443

Rules 添加 4 条：

Rule 1 (清除 sessionKey):
- Type: Add Header, Where: Response
- New Name: Set-Cookie
- New Value: sessionKey=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax

Rule 2 (清除 routingHint):
- Type: Add Header, Where: Response
- New Name: Set-Cookie
- New Value: routingHint=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax

Rule 3 (改状态码):
- Type: Response Status, Where: Response
- New Value: 401 Unauthorized

Rule 4 (改响应体):
- Type: Body, Where: Response
- New Value: {"type":"error","error":{"type":"session_expired","message":"Session expired"}}

点击 OK 保存。
            """.strip()
        })

        # Step 8: 测试
        steps.append({
            "title": "测试清理效果",
            "auto": False,
            "content": f"""
1. Charles 点击垃圾桶图标清空记录
2. {device_type} 彻底划掉 Claude App（上滑多任务）
3. 重新打开 Claude App

观察：
- Charles 左侧应出现 claude.ai > api > account?
- Claude App 应回到登录页（显示 Continue with Google/Apple/Email）

如果仍显示 "Something went wrong"，检查：
- {device_type} 是否关闭了 VPN/小火箭
- Charles 中 account? 请求的状态码是否为 401
            """.strip()
        })

        # Step 9: 清理
        steps.append({
            "title": "成功后清理",
            "auto": False,
            "content": f"""
回到登录页后，立即清理：

1. Charles: Tools > Rewrite > 取消 Enable Rewrite
2. Charles: Proxy > SSL Proxying Settings > 取消 Enable SSL Proxying
3. {device_type}: Wi-Fi 代理改回 Off
4. {device_type}: Settings > General > VPN & Device Management
   删除 Charles 描述文件
5. {device_type}: Settings > General > About > Certificate Trust Settings
   关闭 Charles 证书信任

然后正常登录新账号即可。
            """.strip()
        })

        return steps

    def print_guide(self, device_type: str = "iphone"):
        """打印完整指导"""
        env = self.detect_environment()
        steps = self.generate_guide(env, device_type)

        print("\n" + "=" * 60)
        print("🧹 Claude iOS Session 清理指南")
        print("=" * 60)

        for i, step in enumerate(steps, 1):
            print(f"\n{'─' * 60}")
            auto_mark = "🤖" if step["auto"] else "👤"
            print(f"{auto_mark} Step {i}: {step['title']}")
            print("─" * 60)
            print(step["content"])

        print("\n" + "=" * 60)
        print("⚠️  免责声明")
        print("=" * 60)
        print("""
本工具仅用于清理你自己设备上残留的旧登录态，让 Claude App 回到登录页。

它不能：
- 解冻被冻结的 Claude 账号
- 绕过 Claude 的风控或地区限制
- 用于任何非法目的

账号被冻结仍需通过官方渠道申诉。
        """.strip())


def interactive_guide():
    """交互式指导"""
    generator = GuideGenerator()

    print("\n🧹 Claude iOS Session Reset")
    print("=" * 50)

    # 检测设备
    env = generator.detect_environment()

    print(f"\n环境检测:")
    print(f"  操作系统: {env['os']}")
    print(f"  Charles 安装: {'✅' if env['charles_installed'] else '❌'}")
    print(f"  Charles 运行: {'✅' if env['charles_running'] else '❌'}")
    print(f"  本机 IP: {env['local_ip']}")
    print(f"  代理端口: {env['proxy_port']}")

    # 选择设备
    print("\n选择设备类型:")
    print("1. iPhone")
    print("2. iPad")
    choice = input("\n请输入数字 (1/2): ").strip()

    device_type = "iphone" if choice == "1" else "ipad"

    # 生成并打印指导
    generator.print_guide(device_type)

    # 询问是否需要自动配置
    if env["charles_installed"] and env["charles_running"]:
        print("\n" + "=" * 60)
        auto = input("\n是否尝试自动配置 Charles? (y/n): ").strip().lower()
        if auto == 'y':
            from charles_utils import main as auto_config
            auto_config()


if __name__ == "__main__":
    interactive_guide()
