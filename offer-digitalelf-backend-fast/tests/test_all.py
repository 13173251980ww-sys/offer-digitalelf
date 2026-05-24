"""
开发测试脚本集合

包含各种功能测试代码（开发阶段使用，现均已注释）：
  - DashScope API Key 环境变量读取测试
  - WebSocket 连接测试
  - 大模型 TTS 语音合成回复测试
  - 麦克风输入测试
  - 摄像头画面采集测试

关键依赖：
  - DashScope SDK (Apache 2.0 License) - 阿里云 AI 服务
  - websocket-client (BSD License) - WebSocket 客户端
  - python-dotenv (BSD 3-Clause License) - 环境变量加载
  - OpenCV / opencv-python (Apache 2.0 License) - 摄像头采集
  - PyAudio (MIT License) - 麦克风音频采集
"""

# 测试API_KEY是否能从环境变量中正确读取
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


# #测试websocket连接
# import json
# import websocket
# import os
# from dotenv import load_dotenv
# import threading
#
# # 加载 .env
# load_dotenv()
#
# API_KEY = os.getenv("DASHSCOPE_API_KEY")
#
# if not API_KEY:
#     raise ValueError("没有读取到 DASHSCOPE_API_KEY")
#
# API_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime"
#
# headers = [
#     f"Authorization: Bearer {API_KEY}"
# ]
#
# def on_open(ws):
#     print("WebSocket 已连接")
#
#     # 把当前 session 的能力设置为：
#     # 只使用 text 模态
#
#     event = {
#         "type": "session.update",
#         "session": {
#             "modalities": ["text"]
#         }
#     }
#
#     ws.send(json.dumps(event))
#     print("已发送测试消息")
#
#     # 3秒后自动关闭
#     threading.Timer(3, ws.close).start()
#
# def on_message(ws, message):
#     print("收到服务器消息：")
#     # "把服务器发来的 JSON 解析后，再格式化打印，中文正常显示"
#     print(json.dumps(json.loads(message), indent=2, ensure_ascii=False))
#
# def on_error(ws, error):
#     print("发生错误：", error)
#
# def on_close(ws, close_status_code, close_msg):
#     print("连接关闭")
#     print(close_status_code, close_msg)
#
# def test_websocket_connection():
#
#     ws = websocket.WebSocketApp(
#         API_URL,
#         header=headers,
#         on_open=on_open,
#         on_message=on_message,
#         on_error=on_error,
#         on_close=on_close
#     )
#
#     ws.run_forever()


# #测试大模型回复语音
# import json
# import websocket
# import os
# from dotenv import load_dotenv
# import threading
# import base64
# import wave
# # 加载 .env
# load_dotenv()
#
# API_KEY = os.getenv("DASHSCOPE_API_KEY")
#
# if not API_KEY:
#     raise ValueError("没有读取到 DASHSCOPE_API_KEY")
#
# API_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime"
#
# headers = [
#     f"Authorization: Bearer {API_KEY}"
# ]
#
# # 保存音频数据
# audio_chunks = []
#
#
# def on_open(ws):
#     print("WebSocket 已连接")
#
#     # 配置 session
#     # ["text", "audio"]：输出文本与音频
#     session_event = {
#         "type": "session.update",
#         "session": {
#             "modalities": ["text", "audio"],
#             "output_audio_format": "wav"
#         }
#     }
#
#     ws.send(json.dumps(session_event))
#     print("session.update 已发送")
#
#     # 用户消息
#     message_event = {
#         "type": "conversation.item.create",
#         "item": {
#             "type": "message",
#             "role": "user",
#             "content": [
#                 {
#                     "type": "input_text",
#                     "text": "你好，请用中文介绍一下你自己"
#                 }
#             ]
#         }
#     }
#
#     ws.send(json.dumps(message_event))
#     print("用户消息已发送")
#
#     # 开始生成
#     response_event = {
#         "type": "response.create"
#     }
#
#     ws.send(json.dumps(response_event))
#     print("response.create 已发送")
#
#     # 15秒后关闭
#     threading.Timer(15, ws.close).start()
#
#
# def on_message(ws, message):
#     data = json.loads(message)
#
#     msg_type = data.get("type")
#
#     print(f"\n收到事件: {msg_type}")
#
#     # 文本输出
#     if msg_type == "response.text.delta":
#         delta = data.get("delta", "")
#         print(delta, end="", flush=True)
#
#     # 音频输出
#     elif msg_type == "response.audio.delta":
#         delta = data.get("delta")
#
#         if delta:
#             audio_chunks.append(delta)
#             print("收到音频 chunk")
#
#     # 回复完成
#     elif msg_type == "response.done":
#         print("\n模型回复完成")
#
#         save_audio()
#
#
#
# def save_audio():
#     if not audio_chunks:
#         print("没有收到音频数据")
#         return
#
#     print("正在保存音频文件...")
#
#     audio_bytes = b""
#
#     for chunk in audio_chunks:
#         audio_bytes += base64.b64decode(chunk)
#
#     # 创建合法 wav 文件
#     with wave.open("output.wav", "wb") as wf:
#         wf.setnchannels(1)       # 单声道
#         wf.setsampwidth(2)       # 16bit = 2字节
#         wf.setframerate(24000)   # 采样率（DashScope通常是24000）
#         wf.writeframes(audio_bytes)
#
#     print("音频已保存为 output.wav")
#
#
# def on_error(ws, error):
#     print("发生错误：", error)
#
#
# def on_close(ws, close_status_code, close_msg):
#     print("\n连接关闭")
#     print(close_status_code, close_msg)
#
#
# def test_websocket_connection():
#     ws = websocket.WebSocketApp(
#         API_URL,
#         header=headers,
#         on_open=on_open,
#         on_message=on_message,
#         on_error=on_error,
#         on_close=on_close
#     )
#
#     ws.run_forever()
#
#
# if __name__ == "__main__":
#     test_websocket_connection()


# 测试大模型回复语音
import json
import websocket
import os
from dotenv import load_dotenv
import threading
import base64
import wave
# 加载 .env
# load_dotenv()
#
# API_KEY = os.getenv("DASHSCOPE_API_KEY")
#
# if not API_KEY:
#     raise ValueError("没有读取到 DASHSCOPE_API_KEY")
#
# API_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime"
#
# headers = [
#     f"Authorization: Bearer {API_KEY}"
# ]
#
# # 保存音频数据
# audio_chunks = []
#
#
# def on_open(ws):
#     print("WebSocket 已连接")
#
#     # 配置 session
#     # ["text", "audio"]：输出文本与音频
#     session_event = {
#         "type": "session.update",
#         "session": {
#             "modalities": ["text", "audio"],
#             "output_audio_format": "wav"
#         }
#     }
#
#     ws.send(json.dumps(session_event))
#     print("session.update 已发送")
#
#     # 读取 wav 文件
#     with wave.open("test.wav", "rb") as wf:
#         pcm_data = wf.readframes(wf.getnframes())
#
#     # 转 base64
#     audio_base64 = base64.b64encode(pcm_data).decode("utf-8")
#
#     # 发送音频
#     audio_event = {
#         "type": "conversation.item.create",
#         "item": {
#             "type": "message",
#             "role": "user",
#             "content": [
#                 {
#                     "type": "input_audio",
#                     "audio": audio_base64
#                 }
#             ]
#         }
#     }
#
#     ws.send(json.dumps(audio_event))
#     print("语音消息已发送")
#
#     # 开始生成
#     response_event = {
#         "type": "response.create"
#     }
#
#     ws.send(json.dumps(response_event))
#     print("response.create 已发送")
#
#     # 15秒后关闭
#     threading.Timer(15, ws.close).start()
#
#
# def on_message(ws, message):
#     data = json.loads(message)
#
#     msg_type = data.get("type")
#
#     print(f"\n收到事件: {msg_type}")
#
#     # 文本输出
#     if msg_type == "response.text.delta":
#         delta = data.get("delta", "")
#         print(delta, end="", flush=True)
#
#     # 音频输出
#     elif msg_type == "response.audio.delta":
#         delta = data.get("delta")
#
#         if delta:
#             audio_chunks.append(delta)
#             print("收到音频 chunk")
#
#     # 回复完成
#     elif msg_type == "response.done":
#         print("\n模型回复完成")
#
#         save_audio()
#
#
#
# def save_audio():
#     if not audio_chunks:
#         print("没有收到音频数据")
#         return
#
#     print("正在保存音频文件...")
#
#     audio_bytes = b""
#
#     for chunk in audio_chunks:
#         audio_bytes += base64.b64decode(chunk)
#
#     # 创建合法 wav 文件
#     with wave.open("output.wav", "wb") as wf:
#         wf.setnchannels(1)       # 单声道
#         wf.setsampwidth(2)       # 16bit = 2字节
#         wf.setframerate(24000)   # 采样率（DashScope通常是24000）
#         wf.writeframes(audio_bytes)
#
#     print("音频已保存为 output.wav")
#
#
# def on_error(ws, error):
#     print("发生错误：", error)
#
#
# def on_close(ws, close_status_code, close_msg):
#     print("\n连接关闭")
#     print(close_status_code, close_msg)
#
#
# def test_websocket_connection():
#     ws = websocket.WebSocketApp(
#         API_URL,
#         header=headers,
#         on_open=on_open,
#         on_message=on_message,
#         on_error=on_error,
#         on_close=on_close
#     )
#
#     ws.run_forever()
#
#
# if __name__ == "__main__":
#     test_websocket_connection()


# 测试麦克风输入
# import os
# import json
# import base64
# import threading
# import websocket
# import sounddevice as sd
# import numpy as np
# from dotenv import load_dotenv
#
# load_dotenv()
#
# API_KEY = os.getenv("DASHSCOPE_API_KEY")
#
# if not API_KEY:
#     raise ValueError("没有读取到 DASHSCOPE_API_KEY")
#
# API_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime"
#
# headers = [
#     f"Authorization: Bearer {API_KEY}"
# ]
#
# # 音频参数
# SAMPLE_RATE = 16000
# CHANNELS = 1
# DTYPE = "int16"
#
# # 保存返回音频
#
#
# # H audio_chunks = []
#
#
# audio_stream = sd.OutputStream(
#     samplerate=24000,
#     channels=1,
#     dtype="int16"
# )
#
# audio_stream.start()
# print(sd.query_devices())
#
# def send_microphone_audio(ws):
#     """
#     持续从麦克风读取音频并发送
#     """
#
#     def callback(indata, frames, time, status):
#         print(np.max(indata))
#         if status:
#             print(status)
#
#         # numpy -> bytes
#         audio_bytes = indata.tobytes()
#
#         # base64编码
#         audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
#
#         # append事件
#         event = {
#             "type": "input_audio_buffer.append",
#             "audio": audio_base64
#         }
#
#         ws.send(json.dumps(event))
#
#     # 打开麦克风流
#     with sd.InputStream(
#             device=2,
#             samplerate=SAMPLE_RATE,
#             channels=CHANNELS,
#             dtype=DTYPE,
#             blocksize=1600,
#             callback=callback
#     ):
#
#         print("开始录音，按 Ctrl+C 停止")
#
#         while True:
#             sd.sleep(1000)
#
#
# def on_open(ws):
#     print("WebSocket 已连接")
#
#     # session 配置
#     session_event = {
#         "type": "session.update",
#         "session": {
#             "modalities": ["text", "audio"],
#
#             # 输入格式
#             "input_audio_format": "pcm16",
#
#             # 输出格式
#             "output_audio_format": "pcm16",
#
#             # turn detection
#             "turn_detection": {
#                 "type": "server_vad",
#                 "threshold": 0.5,
#                 "prefix_padding_ms": 300,
#                 "silence_duration_ms": 800
#             }
#         }
#     }
#
#     ws.send(json.dumps(session_event))
#     print("session.update 已发送")
#
#     # 开启麦克风线程
#     threading.Thread(
#         target=send_microphone_audio,
#         args=(ws,),
#         daemon=True
#     ).start()
#
#
# def on_message(ws, message):
#     data = json.loads(message)
#
#     msg_type = data.get("type")
#
#     print(f"\n收到事件: {msg_type}")
#
#     # 文本流
#     if msg_type == "response.text.delta":
#         delta = data.get("delta", "")
#         print(delta, end="", flush=True)
#
#     # 音频流
#     # H elif msg_type == "response.audio.delta":
#     #
#     #     delta = data.get("delta")
#     #
#     #     if delta:
#     #         audio_chunks.append(delta)
#
#     elif msg_type == "response.audio.delta":
#
#         delta = data.get("delta")
#
#         if delta:
#             audio_bytes = base64.b64decode(delta)
#
#             audio_array = np.frombuffer(
#                 audio_bytes,
#                 dtype=np.int16
#             )
#
#             audio_stream.write(audio_array)
#
#
#     # # 回复完成
#     # elif msg_type == "response.done":
#     #
#     #     print("\n模型回复完成")
#     #
#     #     save_audio()
#
#
# # def save_audio():
# #     if not audio_chunks:
# #         print("没有收到音频")
# #         return
# #
# #     audio_bytes = b""
# #
# #     for chunk in audio_chunks:
# #         audio_bytes += base64.b64decode(chunk)
# #
# #     with open("output.pcm", "wb") as f:
# #         f.write(audio_bytes)
# #
# #     print("音频已保存 output.pcm")
#
#
# def on_error(ws, error):
#     print("错误:", error)
#
#
# def on_close(ws, close_status_code, close_msg):
#     print("连接关闭")
#     print(close_status_code, close_msg)
#
#
# def main():
#     ws = websocket.WebSocketApp(
#         API_URL,
#         header=headers,
#         on_open=on_open,
#         on_message=on_message,
#         on_error=on_error,
#         on_close=on_close
#     )
#
#     ws.run_forever()
#
#
#
# if __name__ == "__main__":
#     main()

# 测试视频摄像头


# import os
# import json
# import base64
# import threading
# import websocket
# import sounddevice as sd
# import numpy as np
#
# import cv2
# import time
#
# from dotenv import load_dotenv
#
#
# # 加载模型配置
# load_dotenv()
#
# API_KEY = os.getenv("DASHSCOPE_API_KEY")
#
# if not API_KEY:
#     raise ValueError("没有读取到 DASHSCOPE_API_KEY")
#
# API_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3.5-omni-plus-realtime"
#
# headers = [
#     f"Authorization: Bearer {API_KEY}"
# ]
#
#
#
# # 音频参数
# SAMPLE_RATE = 16000
# CHANNELS = 1
# DTYPE = "int16"
#
# # 保存返回音频
# audio_stream = sd.OutputStream(
#     samplerate=24000,
#     channels=1,
#     dtype="int16"
# )
#
# audio_stream.start()
# print(sd.query_devices())
#
#
# def send_microphone_audio(ws):
#     """
#     持续从麦克风读取音频并发送
#     """
#
#     def callback(indata, frames, time, status):
#         print(np.max(indata))
#         if status:
#             print(status)
#
#         # numpy -> bytes
#         audio_bytes = indata.tobytes()
#
#         # base64编码
#         audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
#
#         # append事件
#         event = {
#             "type": "input_audio_buffer.append",
#             "audio": audio_base64
#         }
#
#         ws.send(json.dumps(event))
#
#     # 打开麦克风流
#     with sd.InputStream(
#             device=2,
#             samplerate=SAMPLE_RATE,
#             channels=CHANNELS,
#             dtype=DTYPE,
#             blocksize=1600,
#             callback=callback
#     ):
#
#         print("开始录音，按 Ctrl+C 停止")
#
#         while True:
#             sd.sleep(1000)
#
#
# def send_camera_frames(ws):
#     cap = cv2.VideoCapture(0)
#
#     if not cap.isOpened():
#         print("摄像头打开失败")
#         return
#
#     print("摄像头已启动")
#
#     while True:
#
#         ret, frame = cap.read()
#
#         if not ret:
#             continue
#
#         # 缩小分辨率
#         frame = cv2.resize(frame, (640, 480))
#
#         # jpg压缩
#         _, buffer = cv2.imencode(
#             ".jpg",
#             frame,
#             [cv2.IMWRITE_JPEG_QUALITY, 70]
#         )
#
#         image_base64 = base64.b64encode(
#             buffer.tobytes()
#         ).decode("utf-8")
#
#         event = {
#             "type": "input_image_buffer.append",
#             "image": image_base64
#         }
#
#         ws.send(json.dumps(event))
#
#         # 约5fps
#         time.sleep(0.2)
#
#
# def on_open(ws):
#     print("WebSocket 已连接")
#
#     # session 配置
#     session_event = {
#         "type": "session.update",
#         "session": {
#             "modalities": ["text", "audio"],
#
#             # 输入格式
#             "input_audio_format": "pcm16",
#
#             # 输出格式
#             "output_audio_format": "pcm16",
#
#             # turn detection
#             "turn_detection": {
#                 "type": "server_vad",
#                 "threshold": 0.5,
#                 "prefix_padding_ms": 300,
#                 "silence_duration_ms": 800
#             }
#         }
#     }
#
#     ws.send(json.dumps(session_event))
#     print("session.update 已发送")
#
#     # 开启麦克风线程
#     threading.Thread(
#         target=send_microphone_audio,
#         args=(ws,),
#         daemon=True
#     ).start()
#
#     threading.Thread(
#     target=send_camera_frames,
#     args=(ws,),
#     daemon=True
#     ).start()
#
#
# def on_message(ws, message):
#     data = json.loads(message)
#
#     msg_type = data.get("type")
#
#     print(f"\n收到事件: {msg_type}")
#
#     # 文本流
#     if msg_type == "response.text.delta":
#         delta = data.get("delta", "")
#         print(delta, end="", flush=True)
#
#
#
#     elif msg_type == "response.audio.delta":
#
#         delta = data.get("delta")
#
#         if delta:
#             audio_bytes = base64.b64decode(delta)
#
#             audio_array = np.frombuffer(
#                 audio_bytes,
#                 dtype=np.int16
#             )
#
#             audio_stream.write(audio_array)
#
#
# def on_error(ws, error):
#     print("错误:", error)
#
#
# def on_close(ws, close_status_code, close_msg):
#     print("连接关闭")
#     print(close_status_code, close_msg)
#
#
# def main():
#     ws = websocket.WebSocketApp(
#         API_URL,
#         header=headers,
#         on_open=on_open,
#         on_message=on_message,
#         on_error=on_error,
#         on_close=on_close
#     )
#
#     ws.run_forever()
#
#
# if __name__ == "__main__":
#     main()

# python tests/test_all.py
