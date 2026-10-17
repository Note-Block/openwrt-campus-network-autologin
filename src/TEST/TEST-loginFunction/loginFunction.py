# -*- coding: utf-8 -*-
import requests
import socket
import random
import os
import time

CHECK_URL = 'http://192.168.2.50/api/account/check'
LOGIN_URL = 'http://192.168.2.50/api/account/login'
PORTAL_BASE = 'http://192.168.2.50/tpl/default/login_account.html'

def get_host_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('192.168.2.50', 80))
        ip = s.getsockname()[0]
    except:
        ip = "10.220.10.30"  # 备用ip
    finally:
        s.close()
    return ip

def wait_for_network(target_host='192.168.2.50', timeout=30):
    """
    智能 IP 绑定与连通性双重锁：
    必须等 wlan0 真正从学校 DHCP 服务器拿到有效内网 IP，且能成功建立 TCP 握手才放行。
    """
    print("[Network Guard] 正在等待无线网卡获取 IP 并连通网关...")
    start_time = time.time()
    
    # 强制先给底层硬件 2 秒反应时间
    time.sleep(2)
    
    while time.time() - start_time < timeout:
        current_ip = get_host_ip()
        
        # 如果拿到的还是备用静态 IP，说明 DHCP 还没分配成功，继续死等
        if current_ip == "10.220.10.30":
            time.sleep(1)
            continue
            
        # 走到这里说明已经拿到 IP 了，尝试进行高效率的轻量级 TCP 探测
        try:
            s = socket.create_connection((target_host, 80), timeout=1.5)
            s.close()
            print(f"[Network Guard] 🎉 连通成功！当前分配到的 IP: {current_ip}")
            return True
        except:
            # 有了 IP 但网关还没响应，多睡一下继续
            time.sleep(1.5)
            
    print("[Network Guard] 🔴 严重警告：网络获取超时！")
    return False

def get_current_mac():
    try:
        with os.popen("ifconfig wlan0") as f:
            output = f.read()
        import re
        mac_match = re.search(r"HWaddr\s+([0-9a-fA-F:]{17})|ether\s+([0-9a-fA-F:]{17})", output)
        if mac_match:
            return mac_match.group(1) or mac_match.group(2)
    except:
        pass
    return "d6:19:90:83:9d:71"

def safe_tty_echo(msg, color_code="\033[0m"):
    try:
        clean_msg = str(msg).replace('"', '').replace("'", "").replace("(", "[").replace(")", "]")
        os.system(f'echo "{color_code}{clean_msg}\033[0m" > /dev/tty1')
    except:
        pass

def change_wlan0_mac():
    print("[MAC Changer] 更换mac")
    suffix = [f"{random.randint(0, 255):02x}" for _ in range(5)]
    new_mac = f"5e:{':'.join(suffix)}"
    print(f"[MAC Changer] wlan0 MAC 变更为: {new_mac}")
    
    safe_tty_echo(f"lF():\tChange MAC to {new_mac}", "\033[1;93m")
    
    os.system("ifconfig wlan0 down")
    os.system(f"ifconfig wlan0 hw ether {new_mac}")
    os.system("ifconfig wlan0 up")
    
    print("[MAC Changer] MAC 更改已下发，拦截等待学校 DHCP 分配 IP...")
    
    # 核心拦截点
    network_ready = wait_for_network('192.168.2.50', timeout=30)
    
    if network_ready:
        safe_tty_echo("lF():\tChange is Done. Network Ready.", "\033[1;92m")
    else:
        safe_tty_echo("lF():\tChange Done but Network Timeout.", "\033[1;31m")

def loginFunction(username, full_id):
    password = str(full_id)[-6:]
    
    # 确保执行具体的登录前，网络不是盲目断开状态
    if get_host_ip() == "10.220.10.30":
        if not wait_for_network('192.168.2.50', timeout=5):
            print("[lF Error] 判定当前没有局域网合法 IP，拒绝发送无效报文。")
            return -1
        
    local_ip = get_host_ip()
    local_mac = get_current_mac()
    
    portal_url = f"{PORTAL_BASE}?ip={local_ip}&mac={local_mac.replace(':', '%3A')}&nasId=2&url=&wlanacip=10.220.0.1&wlanacname=to_radius&wlanuserip={local_ip}"
    
    session = requests.Session()
    
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7,en-GB;q=0.6,ja;q=0.5',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'DNT': '1',
        'Origin': 'http://192.168.2.50',
        'Pragma': 'no-cache',
        'Referer': portal_url,
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36 Edg/149.0.0.0',
        'X-CSRF-Token': 'dBvVVtJ2OvuYHmAZqG0WQX38QB0=',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    session.cookies.set('yudear', 'MTc4MjE5MDk1NXxEWDhFQVFMX2dBQUJFQUVRQUFBeV80QUFBUVp6ZEhKcGJtY01DZ0FJWTNOeVpsTmhiSFFHYzNSeWFXNW5EQklBRUU1MVMyaHdSMmxxYUV0MWNtMHphVWs9fEkgbY4qsbqSxYK83SUqBu2XEyFm_6B84A9qoCLSQimH', domain='192.168.2.50')

    payload = {
        'username': username,
        'password': password,
        'nasId': '2',
        'userIpv4': local_ip,
        'userMac': local_mac,
        'isp': 'local',
        'timeLimit': ''
    }

    # =================【步骤一：前置 check 哨兵接口】=================
    try:
        print(f"[lF Debug] 正在发送前置 check 握手包 [MAC: {local_mac}]...")
        check_res = session.post(CHECK_URL, headers=headers, data=payload, timeout=5)
        print(f"[lF Debug] check 接口回应状态码: {check_res.status_code}")
    except Exception as e:
        print(f"[lF Warning] 前置 check 请求异常: {e}")

    # =================【步骤二：正式 login 认证接口】=================
    try:
        print(f"[lF Debug] 尝试登录 [账号: {username}]...")
        login_res = session.post(LOGIN_URL, headers=headers, data=payload, timeout=5)
        
        print(f"[lF Debug] 网关返回状态码: {login_res.status_code}")
        print(f"[lF Debug] 网关返回原文: {login_res.text}")
        
        safe_tty_echo(f"lF():\tReturnCode:{login_res.status_code}\tReturnText:{login_res.text}", "\033[1;93m")
            
        if login_res.status_code == 200:
            if "已登录成功" in login_res.text or '"code":0' in login_res.text or "认证成功" in login_res.text:
                safe_tty_echo("lF():\tReturnCode:LoginSuccess  - 1", "\033[1;32m")
                return 1
            elif "账号或密码错误" in login_res.text:
                safe_tty_echo("lF():\tReturnCode:AccOrPasswdError  - 0", "\033[1;31m")
                return 0
            elif "账号不存在" in login_res.text:
                safe_tty_echo("lF():\tReturnCode:NotHaveAcc  - 0", "\033[1;31m")
                return 0
            elif "mac" in login_res.text or "解绑" in login_res.text or "CSRF" in login_res.text or "mismatch" in login_res.text:
                safe_tty_echo("lF():\tReturnCode:MacLock_or_CSRF  - -2", "\033[1;31m")
                return -2
        else:
            safe_tty_echo(f"lF():\tReturnCode:{login_res.status_code}  - -1", "\033[1;31m")
            time.sleep(2)
        return -1

    except Exception as e:
        print(f"[lF Debug] 网络请求核心异常: {e}")
        safe_tty_echo(f"lF():\tException:{str(e)}  - -1", "\033[1;31m")
        return -1