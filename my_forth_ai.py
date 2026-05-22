import dashscope
from dashscope import Generation
import json
import os
import gradio as gr
"""
第四代 AI 助手 - Gradio Web 版本
功能：流式输出 | 自动记忆 | 多模型选择 | Token 计费 | 对话持久化
"""

# ====================== 配置 ===============================
def load_api_key():
    """加载 API Key：优先从环境变量，其次从 .env 文件"""
    # 优先使用环境变量
    api_key = os.getenv("DASHSCOPE_API_KEY", "")
    if api_key:
        return api_key

    # 尝试从 .env.example 或 .env 文件读取
    for env_file in [".env", ".env.example"]:
        if os.path.exists(env_file):
            try:
                with open(env_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("DASHSCOPE_API_KEY="):
                            api_key = line.split("=", 1)[1].strip()
                            # 移除可能的引号
                            api_key = api_key.strip("'\"")
                            if api_key and api_key != "your-api-key-here":
                                print(f"[OK] 从 {env_file} 文件加载 API Key")
                                return api_key
            except Exception as e:
                print(f"[WARN] 读取 {env_file} 失败: {e}")

    print("[WARN] 未找到 DASHSCOPE_API_KEY")
    print("请在 .env.example 中填写 API Key 或设置环境变量")
    return ""

# 加载 API Key
dashscope.api_key = load_api_key()

HISTORY_FILE = "chat_history.json"
MODEL_LIST = ["qwen-turbo", "qwen-plus"]
DEFAULT_MODEL = "qwen-turbo"
MAX_MEMORY_ROUNDS = 6  # 最大记忆轮数

# 系统提示词
SYSTEM_PROMPT = {
    "role": "system",
    "content": "你是我的个人AI助手，帮助我解答问题、提供建议和陪伴我聊天。请用友好和专业的方式回答我的问题，回答清晰，不啰嗦。"
}

# 模型价格配置（元/1000 tokens）
MODEL_PRICES = {
    "qwen-turbo": {"input": 0.002, "output": 0.006},
    "qwen-plus": {"input": 0.005, "output": 0.015}
}

# 全局状态管理（避免频繁文件IO）
global_messages = None

# ====================== 工具函数 ===============================
def load_history():
    """加载历史记录"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 确保至少有系统提示词
                return data if data else [SYSTEM_PROMPT]
        except (json.JSONDecodeError, Exception) as e:
            print(f"[WARN] 加载历史记录失败: {e}")
            return [SYSTEM_PROMPT]
    return [SYSTEM_PROMPT]

def save_history(messages):
    """保存历史记录"""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[ERROR] 保存历史记录失败: {e}")

def convert_to_chat_history(messages):
    """
    将消息格式转换为 Gradio 6.x chatbot 格式
    Gradio 6.x 使用字典列表格式而非元组列表
    """
    # 跳过系统提示词，只保留 user 和 assistant 消息
    chat_history = [msg for msg in messages if msg.get("role") in ["user", "assistant"]]
    return chat_history

def calculate_cost(usage, model_name):
    """计算 Token 费用"""
    if not usage or model_name not in MODEL_PRICES:
        return None

    input_tokens = usage.get("input_tokens", 0)
    output_tokens = usage.get("output_tokens", 0)
    prices = MODEL_PRICES[model_name]

    cost = (input_tokens / 1000) * prices["input"] + (output_tokens / 1000) * prices["output"]
    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost": cost
    }

# ====================== 核心功能 ===============================
def chat_fn(user_input, chat_history, model_choice):
    """主聊天函数 - 适配 Gradio 6.x 新格式"""
    global global_messages

    # 输入验证
    if not user_input or not user_input.strip():
        yield chat_history, "[WARN] 请输入消息"
        return

    user_input = user_input.strip()

    # 初始化或加载消息历史
    if global_messages is None:
        global_messages = load_history()

    # 添加用户输入
    global_messages.append({"role": "user", "content": user_input})

    full_answer = ""
    usage_info = None

    try:
        # 调用 API
        responses = Generation.call(
            model=model_choice,
            messages=global_messages,
            max_tokens=2048,
            temperature=0.7,
            stream=True
        )

        # 流式输出
        for chunk in responses:
            if chunk.status_code != 200:
                error_msg = f"[ERROR] API 错误: {chunk.code} - {chunk.message}"
                # 更新最后一条 user 消息，添加错误 assistant 回复
                temp_messages = global_messages + [{"role": "assistant", "content": error_msg}]
                yield convert_to_chat_history(temp_messages), "[ERROR] 请求失败"
                return

            full_answer = chunk.output.text
            # 流式输出：临时添加当前的 assistant 回复
            temp_messages = global_messages + [{"role": "assistant", "content": full_answer}]
            yield convert_to_chat_history(temp_messages), "[PROCESSING] 生成中..."

            # 获取 usage 信息
            if hasattr(chunk, "usage") and chunk.usage:
                usage_info = chunk.usage

        # 保存 AI 回复
        if full_answer:
            global_messages.append({"role": "assistant", "content": full_answer})

            # 限制记忆长度（保留系统提示词 + 最近 N 轮对话）
            if len(global_messages) > 1 + MAX_MEMORY_ROUNDS * 2:
                global_messages = [SYSTEM_PROMPT] + global_messages[-(MAX_MEMORY_ROUNDS * 2):]

            save_history(global_messages)

        # 计算费用
        cost_info = calculate_cost(usage_info, model_choice)
        if cost_info:
            status_msg = (
                f"[OK] 完成 | "
                f"输入: {cost_info['input_tokens']} tokens | "
                f"输出: {cost_info['output_tokens']} tokens | "
                f"费用: ¥{cost_info['cost']:.4f}"
            )
        else:
            status_msg = "[OK] 完成"

        yield convert_to_chat_history(global_messages), status_msg

    except Exception as e:
        error_msg = f"[ERROR] 异常: {str(e)}"
        temp_messages = global_messages + [{"role": "assistant", "content": error_msg}]
        yield convert_to_chat_history(temp_messages), "[ERROR] 发生错误"

def clear_history():
    """清空历史记录"""
    global global_messages
    global_messages = [SYSTEM_PROMPT]
    save_history(global_messages)
    return [], "[OK] 历史记录已清空"

def get_help_text():
    """返回帮助信息"""
    help_text = """
## 📖 使用说明

### 功能介绍
- **流式输出**: 实时显示 AI 回复
- **自动记忆**: 自动保存最近 6 轮对话
- **多模型选择**: 支持 qwen-turbo 和 qwen-plus
- **Token 计费**: 实时显示每次对话的 Token 使用和费用
- **对话持久化**: 刷新页面后历史记录依然存在

### 模型说明
- **qwen-turbo**: 便宜快速，适合日常对话（¥0.002/千tokens输入）
- **qwen-plus**: 功能更强，适合复杂任务（¥0.005/千tokens输入）

### 使用提示
1. 在下方输入框输入消息
2. 按回车或点击发送按钮
3. 可随时切换模型
4. 点击"清空历史"重新开始
"""
    return help_text

def load_initial_history():
    """页面加载时显示历史记录"""
    global global_messages
    global_messages = load_history()
    chat_history = convert_to_chat_history(global_messages)
    rounds = len(chat_history)
    status = f"[INFO] 已加载 {rounds} 轮历史对话" if rounds > 0 else "[WELCOME] 欢迎使用 AI 助手"
    return chat_history, status

# ====================== Gradio 界面 ===============================
with gr.Blocks(title="个人AI助手") as demo:
    gr.Markdown("# 私人 AI 聊天助手（通义千问）")
    gr.Markdown("*流式输出 | 自动记忆 | 多模型选择 | Token 计费 | 对话持久化*")

    with gr.Row():
        with gr.Column(scale=3):
            model_select = gr.Dropdown(
                label="模型选择",
                choices=MODEL_LIST,
                value=DEFAULT_MODEL,
                interactive=True
            )
        with gr.Column(scale=1):
            clear_btn = gr.Button("清空历史", variant="secondary")
        with gr.Column(scale=1):
            help_btn = gr.Button("帮助", variant="secondary")

    # 状态栏
    status_box = gr.Textbox(
        label="状态",
        value="欢迎使用",
        interactive=False,
        max_lines=1
    )

    # 聊天界面
    chatbot = gr.Chatbot(
        label="对话记录",
        height=500
    )

    # 输入区域
    with gr.Row():
        msg_input = gr.Textbox(
            label="输入消息",
            placeholder="请输入消息...",
            show_label=False,
            scale=9,
            lines=1,
            max_lines=5
        )
        send_btn = gr.Button("发送", variant="primary", scale=1)

    # 帮助信息（初始隐藏）
    help_text = gr.Markdown(visible=False)

    # ====================== 事件绑定 ===============================
    # 页面加载时加载历史记录
    demo.load(load_initial_history, outputs=[chatbot, status_box])

    # 发送消息（回车键）
    msg_input.submit(
        fn=chat_fn,
        inputs=[msg_input, chatbot, model_select],
        outputs=[chatbot, status_box]
    ).then(
        fn=lambda: "",  # 清空输入框
        outputs=[msg_input]
    )

    # 发送消息（按钮）
    send_btn.click(
        fn=chat_fn,
        inputs=[msg_input, chatbot, model_select],
        outputs=[chatbot, status_box]
    ).then(
        fn=lambda: "",  # 清空输入框
        outputs=[msg_input]
    )

    # 清空历史
    clear_btn.click(
        fn=clear_history,
        outputs=[chatbot, status_box]
    )

    # 帮助按钮
    def toggle_help(current_state):
        if current_state:
            return gr.Markdown(visible=False), "帮助"
        else:
            return gr.Markdown(value=get_help_text(), visible=True), "关闭帮助"

    help_state = gr.State(False)
    help_btn.click(
        fn=lambda state: (not state, gr.Markdown(value=get_help_text(), visible=not state), "关闭帮助" if not state else "帮助"),
        inputs=[help_state],
        outputs=[help_state, help_text, help_btn]
    )

# ====================== 启动 ===============================
if __name__ == "__main__":
    print("="*50)
    print("正在启动 AI 助手...")
    print(f"历史记录文件: {HISTORY_FILE}")
    print(f"API Key 状态: {'已设置' if dashscope.api_key else '未设置'}")
    print("="*50)
    demo.launch(
        inbrowser=True,
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )
