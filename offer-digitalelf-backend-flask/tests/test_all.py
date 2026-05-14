# 测试API_KET是否能从环境变量中正确读取
# from dotenv import load_dotenv
# import os
# def test_dashscope_api_key_exists():
#     load_dotenv()
#
#     api_key = os.getenv("DASHSCOPE_API_KEY")
#
#     # print(api_key)
#
#     assert api_key is not None
#     assert api_key != ""


# 测试baseUrl能否从yaml文件中正确读取
# from pathlib import Path
# import yaml


# config_path = Path("config.yaml")

# with config_path.open("r", encoding="utf-8") as f:
#     config = yaml.safe_load(f)

# base_url = config["llm"]["base_url"]



