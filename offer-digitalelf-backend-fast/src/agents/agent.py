"""
Agent 基类与工厂函数

基于 LangChain (MIT License) 的 ChatTongyi 模型封装，
提供文本调用和图片视觉分析两种接口。

关键依赖：
  - LangChain / langchain-community (MIT License) - LLM 统一接口
  - DashScope SDK (Apache 2.0 License) - 阿里云通义千问模型调用
"""
import base64
import os
from pathlib import Path

# 使用 LangChain 社区适配器调用通义千问模型 (MIT License)
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import HumanMessage, SystemMessage

from ..utils.config import load_prompt, load_format, GLOBAL_CONFIG

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")  # DashScope API 密钥 (Apache 2.0 License)


class Agent:
    """AI Agent 基类，封装 LangChain 模型调用逻辑。

    所有专用 Agent（如 ResumeParseAgent、QuestionGenerateAgent）均继承此类。
    支持纯文本对话和图片 + 文本多模态对话两种模式。
    """

    # 从全局配置读取阿里云模型配置
    aliyun_config = GLOBAL_CONFIG.get("aliyun", {})

    def __init__(self, client, system_prompt: str = ""):
        """初始化 Agent。

        Args:
            client: LangChain ChatTongyi 实例
            system_prompt: 系统提示词（从 prompts/*.md 加载）
        """
        self.client = client
        self.system_prompt = system_prompt

    def _extract_content(self, response) -> str:
        """从 LangChain 响应对象中提取文本内容。

        兼容不同模型返回格式：部分模型返回纯文本字符串，
        部分返回 structured content list。
        """
        content = response.content
        if isinstance(content, list) and content and isinstance(content[0], dict) and "text" in content[0]:
            return content[0]["text"]
        return content

    def invoke(self, user_input: str) -> str:
        """纯文本调用：发送系统提示词 + 用户输入，返回模型回复。

        Args:
            user_input: 用户输入的文本内容

        Returns:
            模型生成的文本回复
        """
        messages = []
        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))
        messages.append(HumanMessage(content=user_input))
        response = self.client.invoke(messages)
        return self._extract_content(response)

    def invoke_with_image(self, user_input: str, image: str) -> str:
        """多模态调用：传入图片进行视觉解析。

        Args:
            user_input: 对图片的描述/提问
            image: 图片路径（本地文件）、data: URL 或 http URL

        Returns:
            模型对图片的分析结果文本

        Raises:
            FileNotFoundError: 本地图片文件不存在时抛出
        """
        messages = []
        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))

        # 处理图片：支持 data: URL、http URL、本地文件路径三种
        if image.startswith("data:") or image.startswith("http"):
            image_url = image
        else:
            img_path = Path(image)
            if not img_path.exists():
                raise FileNotFoundError(f"图片不存在: {image}")
            suffix = img_path.suffix.lower()
            # MIME 类型映射
            mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
            mime = mime_map.get(suffix, "image/jpeg")
            with open(img_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            image_url = f"data:{mime};base64,{b64}"

        # 构建多模态消息（文本 + 图片）
        messages.append(HumanMessage(content=[
            {"type": "text", "text": user_input},
            {"type": "image", "image": image_url},
        ]))
        response = self.client.invoke(messages)
        return self._extract_content(response)


def create_agent(
    model_name: str,
    prompt_name: str = "",
    format_name: str = "",
    temperature: float = 0,
    enable_search: bool = False,
):
    """Agent 工厂函数：创建配置好的 Agent 实例。

    Args:
        model_name: DashScope 模型名称（如 qwen-plus, qwen3-vl-plus）
        prompt_name: 提示词模板名称（对应 prompts/*_prompt.md）
        format_name: 输出格式名称（对应 formats/*_format.py）
        temperature: 模型采样温度，0 为确定性输出，越大越随机
        enable_search: 是否启用联网搜索能力

    Returns:
        配置好的 Agent 实例
    """
    # 创建 ChatTongyi 客户端
    client = ChatTongyi(
        model=model_name,
        dashscope_api_key=DASHSCOPE_API_KEY,
        temperature=temperature,
        model_kwargs={"enable_search": enable_search},
    )

    # 如果指定了输出格式，绑定 JSON Schema response_format
    if format_name:
        fmt = load_format(format_name)
        client = client.bind(response_format=fmt.RESPONSE_FORMAT)

    # 加载系统提示词
    prompt = load_prompt(prompt_name) if prompt_name else ""

    return Agent(client, prompt)
