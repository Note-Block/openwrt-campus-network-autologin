import time
import subprocess
import re
import sys
import json
import os

COLOR_GOLD = "\033[1;33m"       # 金黄
COLOR_SKY_BLUE = "\033[1;36m"   # 天蓝
COLOR_LIGHT_GREEN = "\033[1;32m" # 亮绿
COLOR_LIGHT_RED = "\033[1;31m"   # 亮红
COLOR_LIGHT_YELLOW = "\033[1;93m"# 亮黄
COLOR_WHITE = "\033[0m"        # 白色/重置
COLOR_BOLD = "\033[1m"         # 粗体

# 输出状态文件: 向下一轮运行传递"上次状态"与"上次详细报告时间"
PRINT_STATE_FILE = "/AutologinPy/print_state.json"
REPORT_INTERVAL = 2 * 60 * 60   # 详细报告间隔(秒)


# 打印
def _custom_print(text):
    # 终端
    sys.stdout.write(text)
    sys.stdout.flush()
    
    # 统一控制台日志: 写入 /var/log/wrt-console.log (左屏 tail -F 显示)
    try:
        with open('/var/log/wrt-console.log', 'a', encoding='utf-8') as logf:
            logf.write(text)
            logf.flush()
    except:
        pass

    # tmux 分屏未运行时, 直接写 /dev/tty1 保持原行为
    try:
        if subprocess.run(['pgrep', '-x', 'tmux'], stdout=subprocess.DEVNULL).returncode != 0:
            with open('/dev/tty1', 'w', encoding='utf-8') as tty:
                tty.write(text)
                tty.flush()
    except:
        pass


# 输出状态文件读写
def _load_print_state():
    try:
        with open(PRINT_STATE_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)
                return {
                    "last_state": data.get("last_state"),
                    "last_report_epoch": int(data.get("last_report_epoch", 0)),
                }
    except Exception:
        pass
    # 首次运行: 报告计时从现在开始(两小时后首次详细报告)
    return {"last_state": None, "last_report_epoch": int(time.time())}


def _save_print_state(state):
    try:
        tmp = PRINT_STATE_FILE + ".tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False)
        os.replace(tmp, PRINT_STATE_FILE)
    except Exception:
        pass


# 数据获取
def _get_time_str():
    return time.strftime("%Y:%m:%d-%H:%M:%S")

def _get_time_short_str():
    return time.strftime("%M")

def _get_wifi_ssid():
    # 获取SSID
    try:
        res = subprocess.check_output("iwinfo wlan0 info", shell=True, stderr=subprocess.STDOUT).decode('utf-8')
        match = re.search(r'ESSID:\s*"([^"]+)"', res)
        if match:
            return match.group(1)
    except:
        pass
    return "Unknown-SSID"

def _get_wlan_ip():
    # 获取wlan0的 IPv4
    try:
        res = subprocess.check_output("ifconfig wlan0", shell=True, stderr=subprocess.STDOUT).decode('utf-8')
        match = re.search(r'inet addr:([\d\.]+)', res)
        if match:
            return match.group(1)
    except:
        pass
    return "0.0.0.0"

def _get_wlan_mac():
    # 获取wlan0 MAC地址
    try:
        with open('/sys/class/net/wlan0/address', 'r') as f:
            return f.read().strip()
    except:
        pass
    return "00:00:00:00:00:00"

def _get_wlan_gateway():
    # 获取网关
    try:
        res = subprocess.check_output("route -n", shell=True).decode('utf-8')
        for line in res.split('\n'):
            if line.startswith('0.0.0.0'):
                parts = line.split()
                if len(parts) > 2:
                    return parts[1]
    except:
        pass
    return "0.0.0.0"

def _get_wlan_dns():
    # 获取DNS接口
    try:
        with open('/tmp/resolv.conf.d/resolv.conf.auto', 'r') as f:
            for line in f:
                if line.strip().startswith('nameserver'):
                    return line.split()[1]
    except:
        try:
            with open('/etc/resolv.conf', 'r') as f:
                for line in f:
                    if line.strip().startswith('nameserver'):
                        return line.split()[1]
        except:
            pass
    return "114.114.114.114"

def _get_baidu_ping():
    # ping
    try:
        # 发ping超时 2 秒
        res = subprocess.check_output("ping -c 2 -W 2 baidu.com", shell=True, stderr=subprocess.STDOUT).decode('utf-8')
        # 抓取 avg
        match = re.search(r'min/avg/max[^=]*=\s*[\d\.]+/([\d\.]+)', res)
        if match:
            ping_val = float(match.group(1))
            
            # 颜色匹配
            if ping_val < 30.0:
                color_prefix = COLOR_LIGHT_GREEN
            elif 30.0 <= ping_val < 60.0:
                color_prefix = COLOR_SKY_BLUE
            elif 60.0 <= ping_val < 100.0:
                color_prefix = COLOR_LIGHT_YELLOW
            else:
                color_prefix = COLOR_LIGHT_RED
                
            return f"{color_prefix}{ping_val:.3f}{COLOR_WHITE}"
    except:
        pass
    return f"{COLOR_LIGHT_RED}Failed{COLOR_WHITE}"


# 状态行(变化时输出一句)
def _print_ok_line():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_GREEN} - NetWork is Ok \t\t[{COLOR_LIGHT_GREEN}{COLOR_BOLD}OK{COLOR_WHITE}]\n"
    _custom_print(head)

def _print_no_wifi_line():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_RED} - No Wifi Connection {COLOR_WHITE}\t[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    _custom_print(head)

def _print_no_internet_line():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_RED} - No Internet Connection {COLOR_WHITE}\t[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    _custom_print(head)

def _print_login_fail_line():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_RED} - Login Failed \t\t[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    _custom_print(head)

def _print_redirected_line():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_YELLOW} - Redirected \t\t\t[{COLOR_LIGHT_YELLOW}{COLOR_BOLD}WARING{COLOR_WHITE}]\n"
    _custom_print(head)


# 两小时详细报告
def _print_ok_full():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_GREEN} - NetWork is Ok \t\t[{COLOR_LIGHT_GREEN}{COLOR_BOLD}OK{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
        f"\tPing Baidu:\t{_get_baidu_ping()} ms\n"
    )
    _custom_print(head + body)

def _print_no_wifi_full():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_RED} - No Wifi Connection {COLOR_WHITE}\t[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
    )
    _custom_print(head + body)

def _print_no_internet_full():
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_RED} - No Internet Connection {COLOR_WHITE}\t[{COLOR_LIGHT_RED}{COLOR_BOLD}ERROR{COLOR_WHITE}]\n"
    body = (
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
    )
    _custom_print(head + body)


# 登录成功(低频事件, 保留完整块)
def _print_status_5(account_name):
    head = f"\n{COLOR_GOLD}AutoLoginPy:{COLOR_WHITE}[{_get_time_str()}{COLOR_WHITE}]{COLOR_LIGHT_GREEN} - Logged Success \t\t[{COLOR_LIGHT_GREEN}{COLOR_BOLD}OK{COLOR_WHITE}]\n"
    body = (
        f"\tAccount:\t{COLOR_LIGHT_GREEN}{COLOR_BOLD}{account_name}{COLOR_WHITE}\n"
        f"\tWIFI SSID:\t{COLOR_SKY_BLUE}{_get_wifi_ssid()}{COLOR_WHITE}\n"
        f"\tWLAN IP:\t{COLOR_SKY_BLUE}{_get_wlan_ip()}{COLOR_WHITE}\n"
        f"\tWLAN MAC:\t{COLOR_SKY_BLUE}{_get_wlan_mac()}{COLOR_WHITE}\n"
        f"\tWLAN Gateway:\t{COLOR_SKY_BLUE}{_get_wlan_gateway()}{COLOR_WHITE}\n"
        f"\tWLAN DNS:\t{COLOR_SKY_BLUE}{_get_wlan_dns()}{COLOR_WHITE}\n"
    )
    _custom_print(head + body)


# 外部入口
def PrintFunction(status_code, account_name):
    """
    status_code 映射关系:
      1:网络通畅      (持续状态: 变化时输出一句, 每两小时输出详细报告)
      2:无wifi连接    (同上)
      3:重定向        (每次输出)
      4:登录失败      (持续状态: 变化时输出一句)
      5:登录成功      (低频事件, 每次输出完整信息)
      6:有连接但ping不通 (持续状态: 变化时输出一句, 每两小时输出详细报告)
    """
    state = _load_print_state()
    now = int(time.time())
    changed = False

    # 事件类: 每次都输出
    if status_code == 3:
        _print_redirected_line()
        return
    if status_code == 5:
        _print_status_5(account_name)
        return

    # 持续状态类: 1/2/4/6 —— 变化时输出一句
    if state["last_state"] != status_code:
        if status_code == 1:
            _print_ok_line()
        elif status_code == 2:
            _print_no_wifi_line()
        elif status_code == 4:
            _print_login_fail_line()
        elif status_code == 6:
            _print_no_internet_line()
        state["last_state"] = status_code
        changed = True

    # 两小时详细报告: 正常/无wifi/无法联网
    if (now - state["last_report_epoch"]) >= REPORT_INTERVAL:
        if status_code == 1:
            _print_ok_full()
        elif status_code == 2:
            _print_no_wifi_full()
        elif status_code == 6:
            _print_no_internet_full()
        state["last_report_epoch"] = now
        changed = True

    if changed:
        _save_print_state(state)
