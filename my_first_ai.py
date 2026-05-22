"""
我的第一个AI程序
和千问对话
"""
from pyexpat.errors import messages
from urllib import response

import dashscope
from dashscope import Generation
import os

# 从环境变量加载API Key（推荐方式）
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY", "your-api-key-here")

if dashscope.api_key == "your-api-key-here":
    print("[警告] 请设置 DASHSCOPE_API_KEY 环境变量或修改代码中的 api_key")
    print("获取API Key: https://dashscope.console.aliyun.com/apiKey")
def chat_once():
    """
    和千问对话一次
    """
    print("和千问对话一次")
    print("正在思考...")

    response = Generation.call(
        model="qwen-turbo",
        messages=[{"role": "user", "content": "你好，千问！"}],
        max_tokens=2048,
        temperature=0.7,
    )
    if response.status_code == 200:
        print("qianwen-turbo模型调用成功！")
        print("千问的回答：")
        if response.status_code == 200:
            answer = response.output.text.strip()
            print("AI：", answer)
        else:
            print("错误：AI 未返回有效结果")
            # 打印完整响应，帮你定位问题
            print("完整返回：", response)
    return

def multiple_chat():
    """
    和千问对话多次
    """
    global messages  # 使用全局列表
    messages = []  # 清空历史消息
    print("和千问对话多次")
    print("输入exit退出对话")
    while True:
        User_input = input("你：")
        if User_input == "exit":
            print("退出对话")
            break
        messages.append({"role": "user", "content": User_input})
        response = Generation.call(
            model="qwen-turbo",
            messages=messages,
            max_tokens=2048,
            temperature=0.7,
        )
        if response.status_code == 200:
            print("qianwen-turbo模型调用成功！")
            print("千问的回答：")
            print(response.output.text.strip())
            messages.append({"role": "assistant", "content": response.output.text.strip()})
    
if __name__ == "__main__":
    chat_once()
    answer = input("是否继续和千问对话？(y/n)")
    if answer == "y":
        multiple_chat()