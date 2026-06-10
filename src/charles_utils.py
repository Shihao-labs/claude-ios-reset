#!/usr/bin/env python3
"""
Charles 自动配置工具
自动检测 Charles 状态、获取 IP、配置 ACL/SSL/Rewrite
"""

import os
import re
import socket
import subprocess
import sys
import plistlib
from pathlib import Path
from typing import Optional, List, Tuple


class CharlesConfig:
    """Charles 配置管理器"""

    def __init__(self):
        self.config_path = Path.home() / "Library/Application Support/Charles/profiles/default.cfg.xml"
        self.charles_app = Path("/Applications/Charles.app")

    def is_installed(self) -> bool:
        """检查 Charles 是否已安装"""
        return self.charles_app.exists()

    def is_running(self) -> bool:
        """检查 Charles 是否正在运行"""
        result = subprocess.run(
            ["pgrep", "-x", "Charles"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0

    def get_proxy_port(self) -> int:
        """获取 Charles HTTP 代理端口（默认 8888）"""
        # 尝试从配置文件读取
        if self.config_path.exists():
            content = self.config_path.read_text()
            match = re.search(r'<port>(\d+)</port>', content)
            if match:
                return int(match.group(1))
        return 8888

    def get_local_ip(self) -> str:
        """获取本机局域网 IP"""
        # macOS 优先用 en0
        result = subprocess.run(
            ["ipconfig", "getifaddr", "en0"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            ip = result.stdout.strip()
            if ip:
                return ip

        # 备用方案：通过 UDP 连接获取
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def get_charles_pid(self) -> Optional[int]:
        """获取 Charles 进程 PID"""
        result = subprocess.run(
            ["pgrep", "-x", "Charles"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            try:
                return int(result.stdout.strip().split('\n')[0])
            except ValueError:
                return None
        return None

    def restart(self) -> bool:
        """重启 Charles"""
        try:
            subprocess.run(["killall", "Charles"], check=False)
            subprocess.run(["sleep", "2"], check=False)
            subprocess.run(["open", "-a", "Charles"], check=False)
            return True
        except Exception as e:
            print(f"重启 Charles 失败: {e}")
            return False

    def add_acl_ip(self, ip: str) -> bool:
        """添加 IP 到 Access Control List"""
        if not self.config_path.exists():
            return False

        try:
            content = self.config_path.read_text()

            # 检查 IP 是否已存在
            if f"<int>{ip.split('.')[-1]}</int>" in content:
                return True

            # 构建新的 IP range XML
            ip_parts = [f"<int>{p}</int>" for p in ip.split('.')]
            new_ip_range = f"""      <ipRange>
        <ip>
          {ip_parts[0]}
          {ip_parts[1]}
          {ip_parts[2]}
          {ip_parts[3]}
        </ip>
        <mask>
          <int>255</int>
          <int>255</int>
          <int>255</int>
          <int>255</int>
        </mask>
      </ipRange>
"""

            # 插入到 </ipRanges> 之前
            content = content.replace(
                "    </ipRanges>",
                new_ip_range + "    </ipRanges>"
            )

            self.config_path.write_text(content)
            return True
        except Exception as e:
            print(f"添加 ACL IP 失败: {e}")
            return False

    def enable_ssl_proxying(self, hosts: List[str]) -> bool:
        """启用 SSL Proxying 并添加域名"""
        if not self.config_path.exists():
            return False

        try:
            content = self.config_path.read_text()

            # 检查是否已启用
            if "<enableSSLProxying>true</enableSSLProxying>" in content:
                return True

            # 添加 enableSSLProxying 标志
            if "<sslLocations>" in content:
                # 在 sslLocations 前添加启用标志
                content = content.replace(
                    "    <sslLocations>",
                    "    <enableSSLProxying>true</enableSSLProxying>\n    <sslLocations>"
                )
            else:
                # 创建 sslLocations 节点
                ssl_config = "    <enableSSLProxying>true</enableSSLProxying>\n    <sslLocations>\n      <locationPatterns>\n"
                for host in hosts:
                    ssl_config += f"""        <locationMatch>
          <location>
            <host>{host}</host>
            <port>443</port>
          </location>
        </locationMatch>
"""
                ssl_config += "      </locationPatterns>\n    </sslLocations>\n"

                # 插入到 proxyConfiguration 中
                content = content.replace(
                    "  </proxyConfiguration>",
                    ssl_config + "  </proxyConfiguration>"
                )

            self.config_path.write_text(content)
            return True
        except Exception as e:
            print(f"启用 SSL Proxying 失败: {e}")
            return False

    def setup_rewrite_rules(self) -> bool:
        """配置 Rewrite 规则清理 session"""
        if not self.config_path.exists():
            return False

        try:
            content = self.config_path.read_text()

            # 检查是否已有 rewrite 配置
            if "Claude clear session" in content:
                return True

            # 构建 rewrite 配置 XML
            rewrite_config = """  <rewriteConfiguration>
    <toolEnabled>true</toolEnabled>
    <debug>false</debug>
    <sets>
      <rewriteSet>
        <active>true</active>
        <name>Claude clear session</name>
        <locations>
          <locationMatch>
            <location>
              <protocol>https</protocol>
              <host>claude.ai</host>
              <port>443</port>
              <path>/api/account*</path>
            </location>
            <enabled>true</enabled>
          </locationMatch>
          <locationMatch>
            <location>
              <protocol>https</protocol>
              <host>a-api.anthropic.com</host>
              <port>443</port>
            </location>
            <enabled>true</enabled>
          </locationMatch>
        </locations>
        <rules>
          <rewriteRule>
            <active>true</active>
            <ruleType>add-header</ruleType>
            <matchType>all</matchType>
            <matchRequest>false</matchRequest>
            <matchResponse>true</matchResponse>
            <newHeader>
              <name>Set-Cookie</name>
              <value>sessionKey=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax</value>
            </newHeader>
          </rewriteRule>
          <rewriteRule>
            <active>true</active>
            <ruleType>add-header</ruleType>
            <matchType>all</matchType>
            <matchRequest>false</matchRequest>
            <matchResponse>true</matchResponse>
            <newHeader>
              <name>Set-Cookie</name>
              <value>routingHint=; Path=/; Domain=.claude.ai; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax</value>
            </newHeader>
          </rewriteRule>
          <rewriteRule>
            <active>true</active>
            <ruleType>response-status</ruleType>
            <matchType>all</matchType>
            <matchRequest>false</matchRequest>
            <matchResponse>true</matchResponse>
            <newResponseStatus>401 Unauthorized</newResponseStatus>
          </rewriteRule>
          <rewriteRule>
            <active>true</active>
            <ruleType>body</ruleType>
            <matchType>all</matchType>
            <matchRequest>false</matchRequest>
            <matchResponse>true</matchResponse>
            <replaceEntireBody>true</replaceEntireBody>
            <newBody>{"type":"error","error":{"type":"session_expired","message":"Session expired"}}</newBody>
          </rewriteRule>
        </rules>
      </rewriteSet>
    </sets>
  </rewriteConfiguration>
"""

            # 插入到配置文件中
            if "<rewriteConfiguration>" not in content:
                content = content.replace(
                    "</charles-export>",
                    rewrite_config + "</charles-export>"
                )
                self.config_path.write_text(content)

            return True
        except Exception as e:
            print(f"配置 Rewrite 规则失败: {e}")
            return False


def check_device_connectivity(ip: str, port: int, device_ip: str) -> Tuple[bool, str]:
    """检查设备是否能连接到 Charles"""
    try:
        # 检查 Charles 是否在监听
        result = subprocess.run(
            ["lsof", "-i", f":{port}"],
            capture_output=True,
            text=True
        )
        if "Charles" not in result.stdout:
            return False, f"Charles 没有在端口 {port} 监听"

        return True, "连接正常"
    except Exception as e:
        return False, str(e)


def main():
    """命令行入口"""
    config = CharlesConfig()

    print("=" * 50)
    print("Claude iOS Session Reset - Charles 配置工具")
    print("=" * 50)

    # 1. 检查 Charles 安装
    if not config.is_installed():
        print("\n❌ Charles 未安装")
        print("请访问 https://www.charlesproxy.com/download/ 下载安装")
        sys.exit(1)

    print("\n✅ Charles 已安装")

    # 2. 检查 Charles 运行状态
    if not config.is_running():
        print("\n⚠️  Charles 未运行，正在启动...")
        subprocess.run(["open", "-a", "Charles"])
        input("请等待 Charles 启动完成，按回车继续...")
    else:
        print("\n✅ Charles 正在运行")

    # 3. 获取网络信息
    local_ip = config.get_local_ip()
    proxy_port = config.get_proxy_port()

    print(f"\n📡 本机 IP: {local_ip}")
    print(f"🔌 代理端口: {proxy_port}")

    # 4. 配置 ACL
    print("\n📝 配置 Access Control...")
    print("请输入你的 iPhone/iPad IP 地址（在设备 Wi-Fi 设置中查看）：")
    device_ip = input("> ").strip()

    if device_ip:
        if config.add_acl_ip(device_ip):
            print(f"✅ 已添加 {device_ip} 到 Access Control")
            print("⚠️  需要重启 Charles 使配置生效")
            restart = input("是否现在重启 Charles? (y/n): ").strip().lower()
            if restart == 'y':
                config.restart()
                input("请等待 Charles 重启完成，按回车继续...")
        else:
            print("❌ 添加 ACL 失败")

    # 5. 配置 SSL Proxying
    print("\n🔒 配置 SSL Proxying...")
    hosts = ["claude.ai", "*.anthropic.com"]
    if config.enable_ssl_proxying(hosts):
        print("✅ SSL Proxying 已配置")
    else:
        print("❌ SSL Proxying 配置失败")

    # 6. 配置 Rewrite
    print("\n🔄 配置 Rewrite 规则...")
    if config.setup_rewrite_rules():
        print("✅ Rewrite 规则已配置")
    else:
        print("❌ Rewrite 配置失败")

    print("\n" + "=" * 50)
    print("配置完成！请按以下步骤操作：")
    print("=" * 50)
    print(f"""
1. iPhone/iPad 设置 Wi-Fi 代理：
   服务器: {local_ip}
   端口: {proxy_port}

2. 安装 Charles 证书：
   Safari 访问: http://chls.pro/ssl
   安装后去 Settings > General > About > Certificate Trust Settings 信任

3. 打开 Claude App，应该能回到登录页

4. 成功后清理：
   - Charles: Tools > Rewrite > 取消 Enable Rewrite
   - Charles: Proxy > SSL Proxying Settings > 取消 Enable SSL Proxying
   - iPhone: Wi-Fi 代理改回 Off
   - iPhone: 删除 Charles 证书
""")


if __name__ == "__main__":
    main()
