from loginFunction import loginFunction

def run_test():
    
    test_phone = "18790775618"
    test_full_id = "410506200602140018"


    print(f"登录测试...")



    # 调用函数
    result = loginFunction(test_phone, test_full_id)



    print(result)
if __name__ == "__main__":
    run_test()