import json
import os
import time
import random
# 【显眼注释】此处调用模拟函数，实际项目中请替换为真正的 loginFunction
from SIMULATIONloginFunction import SIMULATIONloginFunction

JSON_FILE = 'accountList.json'
STATUS_FILE = 'status.json'
COOLDOWN_SECONDS = 12 * 60  # 12分钟冷却
INIT_OFFSET = 99 * 60       # 初始偏移 99 分钟

def sync_status(accounts):
    """检查并更新 status.json，确保与 accountList.json 匹配"""
    status = {}
    now = int(time.time())
    # 默认初始时间戳：当前时间减去 99 分钟
    init_time = now - INIT_OFFSET

    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                status = json.load(f)
        except:
            status = {}

    current_phones = {str(a['phone']) for a in accounts}
    status_phones = set(status.keys())

    changed = False
    # 移除已失效账户
    for p in (status_phones - current_phones):
        status.pop(p)
        changed = True
    # 新增账户：初始化 last_use 和 cooldown_until 为 99 分钟前
    for p in (current_phones - status_phones):
        status[p] = {
            "last_use": init_time,
            "cooldown_until": init_time
        }
        changed = True
    
    if changed or not os.path.exists(STATUS_FILE):
        save_status(status)
    return status

def save_status(status):
    """保存状态到 status.json"""
    with open(STATUS_FILE, 'w', encoding='utf-8') as f:
        json.dump(status, f, ensure_ascii=False, indent=2)

def AccountsCheckFunction():
    """
    账户选择与自动重试函数。
    1. 同步并读取 status.json 传递的跨运行信息。
    2. 过滤掉冷却中的账户。
    3. 按最久未使用排序，从前 25% 随机选号。
    4. 遇 0 或 -1 则设 12 分钟冷却并换号。
    返回值：成功返回账户name (如"LiNuo")，失败返回"NULL"
    """
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            accounts = json.load(f)
    except:
        return "NULL"

    status = sync_status(accounts)
    tried_in_this_run = set()

    while True:
        
        
        
        
        
        
        
        now = int(time.time())
        
        # 筛选：非冷却中 且 本次脚本运行内未尝试过
        available = [
            p for p, v in status.items() 
            if v["cooldown_until"] <= now and p not in tried_in_this_run
        ]
        
        if not available:
            return "NULL"  # 无可用账户（全部冷却或异常）

        # 排序：按 last_use 从小到大（最久未使用在前）
        available.sort(key=lambda p: status[p]["last_use"])

        # 选取前 25% 的候选账户
        pick_count = max(1, int(len(available) * 0.25))
        candidates = available[:pick_count]
        
        target_phone = random.choice(candidates)
        tried_in_this_run.add(target_phone)
        
        # 获取对应的账户详情
        acc_detail = next(a for a in accounts if str(a['phone']) == target_phone)

        # 【显眼注释】调用模拟登录函数
        
        
        res = SIMULATIONloginFunction(target_phone, acc_detail['id'])

        os.system(f"echo {target_phone} - {acc_detail['id']} - {res}")#调试
        
        if res == 1:
            # 成功：记录时间，清除冷却，持久化并退出
            status[target_phone]["last_use"] = now
            status[target_phone]["cooldown_until"] = 0
            save_status(status)
            return acc_detail['name']
        else:
            # 失败(0或-1)：记录 12 分钟冷却，持久化并换下一个号
            status[target_phone]["cooldown_until"] = now + COOLDOWN_SECONDS
            save_status(status)
            continue