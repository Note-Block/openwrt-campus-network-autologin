from PrintFunction import PrintFunction
import time

def main():
    print("=== 开始执行终端彩色打印模板测试 ===")
    
    print("\n[测试状态 1]: 网路正常")
    PrintFunction(1)
    time.sleep(0.5)

    print("\n[测试状态 2]: 无 WIFI 连接")
    PrintFunction(2)
    time.sleep(0.5)

    print("\n[测试状态 3]: 被重新定向")
    PrintFunction(3)
    time.sleep(0.5)

    print("\n[测试状态 4]: 登录成功")
    PrintFunction(4, "AccountName")
    time.sleep(0.5)

    print("\n[测试状态 5]: 登录失败(账号全锁)")
    PrintFunction(5)
    time.sleep(0.5)

    print("\n[测试状态 6]: 有无线连接但无广域网连通")
    PrintFunction(6)

if __name__ == "__main__":
    main()