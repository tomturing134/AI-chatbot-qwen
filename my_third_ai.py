import dashscope
from dashscope import Generation
import json
import os
"""
在第二代的基础上进行将不同回答者进行用不同的颜色标注
并且进行注入当前ai的系统设定，这一步将创建个人ai助手的基础
"""
# API Key 设置 - 从环境变量加载（推荐方式）
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY", "")

if not dashscope.api_key:
    print(f"{Color.SYSTEM}[错误] 未设置 DASHSCOPE_API_KEY 环境变量{Color.RESET}")
    print(f"{Color.SYSTEM}请设置环境变量或在 .env 文件中配置{Color.RESET}")
    print(f"{Color.SYSTEM}获取API Key: https://dashscope.console.aliyun.com/apiKey{Color.RESET}")
    exit(1)

class Color:
    USER = "\033[94m"  # 蓝色
    ASSISTANT = "\033[92m"  # 绿色
    SYSTEM = "\033[93m"  # 黄色
    END = "\033[0m"  # 结束颜色
    RESET= "\033[0m"  # 重置颜色

HISTORY_FILE = "chat_history.json"  # 历史记录文件路径
DEFAULT_MODEL = "qwen-turbo"  # 默认模型
#系统ai设定，可调整
system_prompt = {
        "role": "system",
        "content": "你是我的个人AI助手，帮助我解答问题、提供建议和陪伴我聊天。请用友好和专业的方式回答我的问题，回答清晰，不啰嗦。"
    }
#千问价格
MODEL_PRICES = {
    "qwen-turbo": {
        "input": 0.002,  # 每1000个输入token的价格
        "output": 0.006  # 每1000个输出token的价格
    },
    # 可以添加其他模型的价格
    "qwen-plus": {
        "input": 0.005,
        "output": 0.015
    }
}
#帮助信息
def show_help():
    print(f"\n{Color.SYSTEM}帮助信息：{Color.RESET}")
    print(f"{Color.SYSTEM}输入exit退出对话{Color.RESET}")
    print(f"{Color.SYSTEM}输入clear清空对话记录{Color.RESET}")
    print(f"{Color.SYSTEM}输入retry重试上一个问题{Color.RESET}")
    print(f"{Color.SYSTEM}输入model切换模型(turbo/plus){Color.RESET}")
    print(f"{Color.SYSTEM}输入history查看历史记录{Color.RESET}")
    print(f"{Color.SYSTEM}输入help查看帮助信息{Color.RESET}")

def load_history():
    """加载历史记录"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return [system_prompt]  # 如果文件不存在，返回包含系统提示的初始消息列表
    return [system_prompt]

def save_history(messages):
    """保存历史记录"""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"\n{Color.SYSTEM}❌ 保存历史记录时出错：{str(e)}{Color.RESET}")

def chat_stream_multiple():
    print("="*50)
    print(f"{Color.SYSTEM}多轮流式对话+记忆6条记录+颜色区分角色+Token计费+多模型{Color.RESET}")
    print(f"{Color.SYSTEM}输入exit退出对话|输入clear清空对话记录|retry重问|model切换模型|help查看帮助{Color.RESET}")
    print("="*50)

    
    messages = load_history()  # 初始化消息
    max_memory = 6  # 设置最大记忆条数
    current_model = DEFAULT_MODEL  # 默认模型
    last_text = ""  # 用于存储上一次的AI回复文本
    while True:
        user_input = input(f"{Color.USER}你：{Color.RESET}").strip()
        if user_input.lower() == "exit":
            print(f"{Color.SYSTEM}👋 退出对话{Color.RESET}")
            break
        elif user_input.lower() == "clear":
            messages=[system_prompt]  # 重置消息列表，只保留系统提示
            print(f"{Color.SYSTEM}🧹 对话已清空{Color.RESET}")
            continue
        elif user_input.lower() == "retry":
            if last_text:
                print(f"{Color.SYSTEM}🔄 重试上一个问题{Color.RESET}")
                # 移除上一个AI回复
                if messages and messages[-1]["role"] == "assistant":
                    messages.pop()
                # 重新添加用户输入（可以选择是否保留用户输入）
                messages.append({"role": "user", "content": user_input})
            else:
                print(f"{Color.SYSTEM}⚠️ 没有可重试的内容{Color.RESET}")
            continue
        elif user_input.lower() == "model":
            print(f"{Color.SYSTEM}当前模型：{current_model}{Color.RESET}")
            print("1 qwen-turbo 便宜快速，适合日常使用")
            print("2 qwen-plus 功能更强，适合复杂任务")
            new_model = input(f"{Color.SYSTEM}请输入要切换的模型（turbo/plus）：{Color.RESET}").strip().lower()
            if new_model in MODEL_PRICES:
                current_model = f"qwen-{new_model}"
                print(f"{Color.SYSTEM}✅ 已切换到模型：{current_model}{Color.RESET}")
            else:
                print(f"{Color.SYSTEM}❌ 无效的模型名称{Color.RESET}")
            continue
        elif user_input.lower() == "help":
            show_help()
            continue
        elif user_input.lower() == "history":
            chat_round = (len(messages)-1) // 2
            print(f"{Color.SYSTEM}历史记录（共{chat_round}轮对话）：{Color.RESET}")
            # 显示历史对话内容（跳过system prompt）
            for i, msg in enumerate(messages[1:], 1):
                if msg["role"] == "user":
                    print(f"{Color.USER}[{i}] 你：{msg['content'][:100]}{'...' if len(msg['content']) > 100 else ''}{Color.RESET}")
                elif msg["role"] == "assistant":
                    print(f"{Color.ASSISTANT}[{i}] AI：{msg['content'][:100]}{'...' if len(msg['content']) > 100 else ''}{Color.RESET}")
            if len(messages) == 1:
                print(f"{Color.SYSTEM}暂无历史记录{Color.RESET}")
            continue
        if not user_input:
            print(f"{Color.SYSTEM}⚠️ 请输入内容{Color.RESET}")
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
        print(f"{Color.ASSISTANT}AI：{Color.RESET}", end="", flush=True)
        full_answer = ""
        last_text = ""

        try:
            for chunk in responses:
                # 正确获取状态码
                if chunk.status_code != 200:
                    print(f"\n{Color.SYSTEM}❌ 出错：{chunk.code} - {chunk.message}{Color.RESET}")
                    break

                current_text = chunk.output.text
                # 只打印新增内容（解决重复刷屏）
                new_content = current_text[len(last_text):]
                print(new_content, end="", flush=True)

                last_text = current_text
                full_answer = current_text
                # 计算Token数量和费用
                if hasattr(chunk, "usage"):
                    usage = chunk.usage
            print()  # 换行

            # 保存AI回复到记忆
            if full_answer:
                messages.append({"role": "assistant", "content": full_answer})

            # 限制记忆长度
            if len(messages) > 1 + max_memory * 2:
                messages = [system_prompt] + messages[-(max_memory * 2):]

            # 保存历史记录
            save_history(messages)
            #token计费
            if usage:
                input_tokens = usage.get("input_tokens", 0)
                output_tokens = usage.get("output_tokens", 0)
                total_token= input_tokens + output_tokens
                price=MODEL_PRICES[current_model]
                total_cost = (input_tokens / 1000) * price["input"] + (output_tokens / 1000) * price["output"]
                print(f"{Color.SYSTEM}💰 本次对话Token使用：输入 {input_tokens}，输出 {output_tokens}，总计 {total_cost:.4f}，费用约 ${total_cost:.4f}{Color.RESET}")
        except Exception as e:
            print(f"\n{Color.SYSTEM}❌ 异常：{str(e)}{Color.RESET}")
            
if __name__ == "__main__":
    chat_stream_multiple()