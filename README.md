# 通义千问 AI 助手迭代开发记录

这是一个基于阿里云通义千问API的AI聊天助手项目，展示了从简单命令行到完整Web应用的4个迭代版本。

## 项目概述

本项目使用阿里云DashScope SDK调用通义千问模型，实现了一个功能完整的AI对话助手。项目包含4个版本，展示了从基础到高级的功能迭代过程。

## 功能特性

- 流式输出：实时显示AI回复
- 自动记忆：保存最近N轮对话历史
- 多模型选择：支持qwen-turbo和qwen-plus
- Token计费：实时显示Token使用量和费用
- 对话持久化：历史记录自动保存和加载
- Web界面：使用Gradio构建友好的Web UI（第4代）

## 版本演进

### 第一代：my_first_ai.py
最基础的命令行版本
- 单次对话，无记忆
- 简单的API调用
- 基础错误处理

### 第二代：my_second_ai.py
增强的命令行版本
- 添加对话历史记忆
- 支持流式输出
- 改进的用户体验

### 第三代：my_third_ai.py
功能完整的命令行版本
- 多模型选择（qwen-turbo/qwen-plus）
- Token使用统计和费用计算
- 历史记录持久化
- 完善的命令系统（/history、/clear、/model、/help等）
- 记忆轮数限制（避免Token过多）

### 第四代：my_forth_ai.py [推荐]
基于Gradio 6.x的Web界面版本
- 现代化的Web UI界面
- 所有第三代的功能
- 实时状态显示
- 帮助系统
- 自动加载历史记录
- 兼容Gradio 6.14.0最新版本

详细文档见：[README_forth_ai.md](README_forth_ai.md)

## 快速开始

### 1. 环境要求

- Python 3.7+
- 阿里云通义千问API Key

### 2. 安装依赖

```bash
# 安装Python依赖
pip install dashscope gradio
```

### 3. 配置API Key

复制`.env.example`并填入你的API Key：

```bash
# .env.example 内容
DASHSCOPE_API_KEY=your-api-key-here
```

或设置环境变量：

```bash
# Linux/Mac
export DASHSCOPE_API_KEY=your-api-key-here

# Windows
set DASHSCOPE_API_KEY=your-api-key-here
```

### 4. 运行

**命令行版本（第三代）：**
```bash
python my_third_ai.py
```

**Web版本（第四代，推荐）：**
```bash
python my_forth_ai.py
```

访问 http://127.0.0.1:7860 即可使用

## 模型说明

| 模型 | 价格（输入/输出） | 适用场景 |
|------|-------------------|----------|
| qwen-turbo | ¥0.002/¥0.006 per 1k tokens | 日常对话、快速响应 |
| qwen-plus | ¥0.005/¥0.015 per 1k tokens | 复杂任务、深度分析 |

## 项目结构

```
AI_project/
├── my_first_ai.py          # 第一代：基础版本
├── my_second_ai.py         # 第二代：增强版本
├── my_third_ai.py          # 第三代：完整命令行版
├── my_forth_ai.py          # 第四代：Web界面版（推荐）
├── .env.example            # API Key配置模板
├── .gitignore              # Git忽略配置
├── README.md               # 项目主说明（本文件）
├── README_forth_ai.md      # 第四代详细文档
└── chat_history.json       # 对话历史（自动生成，已忽略）
```

## 技术栈

- **AI模型**：阿里云通义千问（qwen-turbo/qwen-plus）
- **API SDK**：dashscope
- **Web框架**：Gradio 6.14.0
- **语言**：Python 3.x

## 开发亮点

1. **Gradio 6.x兼容性**：完美适配Gradio 6.14.0的最新API变化
2. **数据格式优化**：使用字典列表格式替代元组（Gradio 6.x要求）
3. **Windows平台适配**：解决GBK编码问题，移除emoji字符
4. **全局状态管理**：减少文件I/O，提升性能
5. **安全性**：API Key不提交到Git，使用环境变量管理

## 常见问题

### 1. API Key错误
确保正确配置`.env.example`文件或设置环境变量`DASHSCOPE_API_KEY`

### 2. Gradio版本问题
本项目基于Gradio 6.14.0开发，如遇到兼容性问题，请更新：
```bash
pip install --upgrade gradio
```

### 3. Windows编码问题
如果出现`UnicodeEncodeError`，确保使用第四代代码（已移除emoji）

### 4. 历史记录丢失
检查`chat_history.json`文件是否存在且格式正确

## 许可证

MIT License

## 作者

tomturing134

## 更新日志

### 2026-05-22
- 修复Gradio 6.x数据格式兼容性问题
- 优化Windows平台编码处理
- 完善API Key加载逻辑
- 添加完整文档

### 2026-05-21
- 创建第四代Web界面版本
- 修复第三代命令行版本bug
- 添加Token计费功能

## 参考资源

- [通义千问API文档](https://help.aliyun.com/zh/dashscope/)
- [Gradio官方文档](https://www.gradio.app/docs)
- [DashScope SDK](https://github.com/aliyun/dashscope-sdk-python)
