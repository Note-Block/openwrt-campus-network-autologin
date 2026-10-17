import subprocess
import requests

def NetworkCheckFunction():
    """
    网络检测函数
    返回值:
     -1: 无 WiFi 连接 (wlan0 接口未识别到连接)
      0: 有连接，但 Ping 不通外网
      1: 能 Ping 通，但网页被门户登录重定向 (未检测到“百度一下”)
      2: 网络完全正常
    """
    # 1. 检测 wlan0 是否有连接
    # 通过 iw dev wlan0 link 命令检查是否已连接到 SSID
    try:
        res = subprocess.run(['iw', 'dev', 'wlan0', 'link'], capture_output=True, text=True)
        if "Not connected" in res.stdout:
            return -1
    except Exception:
        # 如果系统没有 iw 命令，尝试读取 /sys/class/net/wlan0/operstate
        try:
            with open('/sys/class/net/wlan0/operstate', 'r') as f:
                if 'down' in f.read():
                    return -1
        except:
            pass

    # 2. Ping 百度 (3次)
    ping_res = subprocess.run(['ping', '-c', '3', 'www.baidu.com'], capture_output=True)
    if ping_res.returncode != 0:
        return 0

    # 3. 检查页面内容
    try:
        # 禁用重定向以获取门户登录页面的真实内容
        response = requests.get("http://www.baidu.com", timeout=5, allow_redirects=True)
        response.encoding = 'utf-8'
        
        # 检查是否包含“百度一下”
        if "百度一下" in response.text:
            return 2
        else:
            return 1
    except Exception:
        # 如果请求失败（例如 DNS 劫持或彻底不通），返回 1 (视作被拦截)
        return 1