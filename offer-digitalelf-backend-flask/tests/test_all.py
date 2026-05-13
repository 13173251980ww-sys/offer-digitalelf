# 测试API_KET是否能从环境变量中正确读取
from dotenv import load_dotenv
import os
def test_dashscope_api_key_exists():
    load_dotenv()

    api_key = os.getenv("DASHSCOPE_API_KEY")

    # print(api_key)

    assert api_key is not None
    assert api_key != ""

