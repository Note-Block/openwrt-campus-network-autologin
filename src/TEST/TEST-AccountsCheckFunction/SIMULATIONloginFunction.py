import random

def SIMULATIONloginFunction(phone, full_id):
    """
    模拟真实的 loginFunction 行为。
    输出 print 仅用于调试，AccountsCheckFunction 内部不含 print。
    """
    # 1: 成功, 0: 异常, -1: 失败
    print("[SIMULATIONloginFunction] 传入参数(",phone,",",full_id,")")
    res = random.choices([1, 0, -1], weights=[40, 30, 30], k=1)[0]
    print(f"[SIMULATIONloginFunction] -> 返回值: {res}")
    return res