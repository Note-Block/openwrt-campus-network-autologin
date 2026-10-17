import time
import subprocess
import re
import sys

# ==========================================
# 标准 ANSI 终端颜色配置 (适用于 Linux 终端)
# ==========================================
COLOR_GOLD = "\033[1;33m"       # 金黄
COLOR_SKY_BLUE = "\033[1;36m"   # 天蓝
COLOR_LIGHT_GREEN = "\033[1;32m" # 亮绿
COLOR_LIGHT_RED = "\033[1;31m"   # 亮红
COLOR_LIGHT_YELLOW = "\033[1;93m"# 亮黄
COLOR_WHITE = "\033[0m"        # 白色/重置
COLOR_BOLD = "\033[1m"         # 粗体

# ==========================================
# 内部多路输出分发工具
# ==========================================
def _custom_print(text):
    """同时向当前标准输出(Console)和 /dev/tty1 设备写入内容"""
    # 1. 正常打印到当前运行脚本的终端
    sys.stdout.write(text)
    sys.stdout.flush()
    
    # 2. 同步写入到 tty1 设备
    try:
        with open('/dev/tty1', 'w', encoding='utf-8') as tty:
            tty.write(text)
            tty.flush()
    except:
        # 防止因权限不足或 tty1 设备不存在导致脚本崩溃
        pass

# ==========================================
# 网络信息自主获取子函数
# ==========================================
def _get_time_str():
    """获取天蓝色格式化时间戳 YYYY:MM:DD-HH:MM:SS"""
    return f"{COLOR_SKY_BLUE}{time.strftime('%Y:%m:%d-%H:%M:%S')}{COLOR_WHITE}"

def _get_wifi_ssid():
    """获取连接的 WIFI SSID"""
    try:
        res = subprocess.run(['iw', 'dev', 'wlan0', 'link'], capture_output=True, text=True)
        match = re.search(r'SSID:\s+(.+)', res.stdout)
        if match:
            return match.group(1).strip()
    except:
        pass
    return "Unknown"

def _get_wlan_ip():
    """获取 wlan0 接口的 IP 地址"""
    try:
        res = subprocess.run(['ip', 'addr', 'show', 'wlan0'], capture_output=True, text=True)
        match = re.search(r'inet\s+([\d\.]+)', res.stdout)
        if match:
            return match.group(1).strip()
    except:
        pass
    return "0.0.0.0"

def _get_wlan_mac():
    """获取 wlan0 接口的 MAC 地址"""
    try:
        with open('/sys/class/net/wlan0/address', 'r') as f:
            return f.read().strip()
    except:
        pass
    return "00:00:00:00:00:00"

def _get_wlan_gateway():
    """获取默认网关地址"""
    try:
        res = subprocess.run(['ip', 'route', 'show', 'dev', 'wlan0'], capture_output=True, text=True)
        match = re.search(r'default\s+via\s+([\d\.]+)', res.stdout)
        if match:
            return match.group(1).strip()
    except:
        pass
    return "0.0.0.0"

def _get_wlan_dns():
    """从 resolv.conf 获取配置的 DNS 地址"""
    try:
        with open('/etc/resolv.conf', 'r') as f:
            for line in f:
                if line.startswith('nameserver'):
                    return line.split()[1].strip()
    except:
        pass
    return "0.0.0.0"

def _get_baidu_ping():
    """Ping 一次百度并提取延迟 ms"""
    try:
        res = subprocess.run(['ping', '-c', '1', '-W', '2', 'www.baidu.com'], capture_output=True, text=True)
        match = re.search(r'time=([\d\.]+)\s+ms', res.stdout)
        if match:
            return match.group(1).strip()
    except:
        pass
    return "Timeout"


# ==========================================
# 独立封装的六种状态打印函数
# ==========================================
def _print_status_1():
    head = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_GREEN}] - Internet is Working {COLOR_WHITE}[{COLOR_LIGHT_GREEN}{COLOR_BOLD}OK{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
        f"\tPing Baidu:\t{COLOR_SKY_BLUE}{_get_baidu_ping()}{COLOR_WHITE} ms\n"
    )
    _custom_print(head + body)

def _print_status_2():
    msg = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_RED}] - No WIFI Connection {COLOR_WHITE}[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    _custom_print(msg)

def _print_status_3():
    msg = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_YELLOW}] - Redirected {COLOR_WHITE}[{COLOR_LIGHT_YELLOW}{COLOR_BOLD}WARING{COLOR_WHITE}]\n"
    _custom_print(msg)

def _print_status_4(account_name):
    head = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_GREEN}] - Login Success {COLOR_WHITE}[{COLOR_LIGHT_GREEN}{COLOR_BOLD}OK{COLOR_WHITE}]\n"
    body = (
        f"\tAccount:\t{COLOR_LIGHT_GREEN}{account_name}{COLOR_WHITE}\n"
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
        f"\tPing Baidu:\t{COLOR_SKY_BLUE}{_get_baidu_ping()}{COLOR_WHITE} ms\n"
    )
    _custom_print(head + body)

def _print_status_5():
    head = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_RED}] - All Account is Locked {COLOR_WHITE}[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
    )
    _custom_print(head + body)

def _print_status_6():
    head = f"{COLOR_GOLD}---AutoLoginPy:[{_get_time_str()}{COLOR_LIGHT_RED}] - No Internet Connection {COLOR_WHITE}[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
    )
    _custom_print(head + body)


# ==========================================
# 顶层统一分发函数接口
# ==========================================
def PrintFunction(status_code, account_name=""):
    """
    分发打印主函数。
    status_code: 1~6 的状态数字
    account_name: 状态4时所需的账户名字字符串
    """
    if status_code == 1:
        _print_status_1()
    elif status_code == 2:
        _print_status_2()
    elif status_code == 3:
        _print_status_3()
    elif status_code == 4:
        _print_status_4(account_name)
    elif status_code == 5:
        _print_status_5()
    elif status_code == 6:
        _print_status_6()