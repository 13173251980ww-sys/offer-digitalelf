import base64
import os
from pathlib import Path

from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import HumanMessage, SystemMessage

from ..utils.config import load_prompt, load_format, GLOBAL_CONFIG

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")

class Agent:
    aliyun_config = GLOBAL_CONFIG.get("aliyun", {})

    def __init__(self, client, system_prompt: str = ""):
        self.client = client
        self.system_prompt = system_prompt

    def _extract_content(self, response) -> str:
        content = response.content
        if isinstance(content, list) and content and isinstance(content[0], dict) and "text" in content[0]:
            return content[0]["text"]
        return content

    def invoke(self, user_input: str) -> str:
        messages = []
        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))
        messages.append(HumanMessage(content=user_input))
        response = self.client.invoke(messages)
        return self._extract_content(response)

    def invoke_with_image(self, user_input: str, image: str) -> str:
        """传入图片进行视觉解析。image 可以是本地文件路径、data: URL 或 http URL。"""
        messages = []
        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))

        if image.startswith("data:") or image.startswith("http"):
            image_url = image
        else:
            img_path = Path(image)
            if not img_path.exists():
                raise FileNotFoundError(f"图片不存在: {image}")
            suffix = img_path.suffix.lower()
            mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
            mime = mime_map.get(suffix, "image/jpeg")
            with open(img_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            image_url = f"data:{mime};base64,{b64}"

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
    client = ChatTongyi(
        model=model_name,
        dashscope_api_key=DASHSCOPE_API_KEY,
        temperature=temperature,
        model_kwargs={"enable_search": enable_search},
    )

    if format_name:
        fmt = load_format(format_name)
        client = client.bind(response_format=fmt.RESPONSE_FORMAT)

    prompt = load_prompt(prompt_name) if prompt_name else ""

    return Agent(client, prompt)

