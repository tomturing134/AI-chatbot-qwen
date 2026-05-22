import dashscope
from dashscope import Generation
import os

# 从环境变量加载API Key（推荐方式）
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY", "your-api-key-here")

if dashscope.api_key == "your-api-key-here":
    print("[警告] 请设置 DASHSCOPE_API_KEY 环境变量或修改代码中的 api_key")
    print("获取API Key: https://dashscope.console.aliyun.com/apiKey")
    exit(1)
def chat_stream_multiple():
    print("="*50)
    print("多轮流式对话+记忆6条记录")
    print("输入exit退出对话|输入clear清空对话记录")
    print("="*50)

    messages = []  # 初始化消息列表
    max_memory = 6  # 设置最大记忆条数
    while True:
        user_input = input("你：")
        if user_input.lower() == "exit":
            print("退出对话")
            break
        elif user_input.lower() == "clear":
            messages.clear()
            print("对话记录已清空")
            continue

        # 添加用户输入到消息列表
        messages.append({"role": "user", "content": user_input})

        # 调用生成接口
        responses = Generation.call(
            model="qwen-turbo",
            messages=messages,
            max_tokens=2048,
            temperature=0.7,
            stream=True  # 启用流式输出
        )

        # 开始接收流式结果
        print("AI：", end="", flush=True)
        full_answer = ""
        last_text = ""

        try:
            for chunk in responses:
                # 正确获取状态码
                if chunk.status_code != 200:
                    print(f"\n❌ 出错：{chunk.code} - {chunk.message}")
                    break

                current_text = chunk.output.text
                # 只打印新增内容（解决重复刷屏）
                new_content = current_text[len(last_text):]
                print(new_content, end="", flush=True)

                last_text = current_text
                full_answer = current_text

            print()  # 换行

            # 保存AI回复到记忆
            if full_answer:
                messages.append({"role": "assistant", "content": full_answer})

            # 限制记忆长度
            if len(messages) > max_memory * 2:
                messages = messages[-(max_memory * 2):]

        except Exception as e:
            print(f"\n❌ 异常：{str(e)}")

if __name__ == "__main__":
    chat_stream_multiple()