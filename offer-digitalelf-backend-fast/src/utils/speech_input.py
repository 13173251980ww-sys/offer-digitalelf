"""
实时语音识别模块 (ASR)

通过 DashScope WebSocket API 进行实时流式语音识别。
使用服务端 VAD（Voice Activity Detection）自动断句，800ms 静音后自动截断。
麦克风采集 16kHz 单声道 16bit PCM 音频，实时推流到阿里云 ASR 服务。

关键依赖：
  - DashScope SDK (Apache 2.0 License) - 阿里云实时语音识别 WebSocket API
  - PyAudio (MIT License) - 跨平台麦克风音频采集
  - websocket-client - WebSocket 连接管理
"""

import base64
import json
import os
import queue
import threading
import time

import pyaudio  # 麦克风音频采集 (MIT License)
import websocket  # WebSocket 客户端
from .config import GLOBAL_CONFIG

_aliyun_config = GLOBAL_CONFIG.get("aliyun", {})

ASR_MODEL = _aliyun_config.get("asr_model", "qwen3-asr-flash-realtime")
ASR_LANGUAGE = _aliyun_config.get("asr_language", "zh")
ASR_SAMPLE_RATE = int(_aliyun_config.get("asr_sample_rate", 16000))
ASR_SILENCE_DURATION_MS = int(_aliyun_config.get("asr_silence_duration_ms", 800))

WS_URL = f"wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model={ASR_MODEL}"
CHUNK_SIZE = 3200  # 100ms per frame at 16kHz mono 16bit

_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")


def _build_event_id() -> str:
    import uuid
    return "evt_" + uuid.uuid4().hex[:16]


def listen_and_transcribe() -> str:
    """打开麦克风录音，服务端 VAD 自动断句，返回识别文本。

    失败或超时返回空字符串，由调用方 fallback 到键盘输入。
    """
    result_queue: queue.Queue[str] = queue.Queue()
    session_ready = threading.Event()
    ws_close_event = threading.Event()
    ws_error: list[Exception] = []

    def _send(ws, msg_dict):
        msg_dict["event_id"] = _build_event_id()
        ws.send(json.dumps(msg_dict, ensure_ascii=False))

    def on_open(ws):
        pass

    def on_message(ws, raw):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return

        event_type = data.get("type", "")

        if event_type == "session.created":
            # 立即配置会话
            _send(ws, {
                "type": "session.update",
                "session": {
                    "modalities": ["text"],
                    "input_audio_format": "pcm",
                    "sample_rate": ASR_SAMPLE_RATE,
                    "enable_input_audio_transcription": True,
                    "transcription": {
                        "language": ASR_LANGUAGE,
                        "input_audio_format": "pcm",
                        "sample_rate": ASR_SAMPLE_RATE,
                    },
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.0,
                        "silence_duration_ms": ASR_SILENCE_DURATION_MS,
                    },
                },
            })

        elif event_type == "session.updated":
            session_ready.set()

        elif event_type == "input_audio_buffer.speech_started":
            print("\n[聆听中] 正在听取回答...")

        elif event_type == "conversation.item.input_audio_transcription.text":
            stash = data.get("stash", "")
            if stash:
                print(f"\r[识别中] {stash}", end="", flush=True)

        elif event_type == "conversation.item.input_audio_transcription.completed":
            transcript = data.get("transcript", "")
            if transcript.strip():
                result_queue.put(transcript.strip())

        elif event_type == "error":
            ws_error.append(RuntimeError(data.get("error", {}).get("message", str(data))))

    def on_error(ws, error):
        if error:
            ws_error.append(error if isinstance(error, Exception) else RuntimeError(str(error)))

    def on_close(ws, code, msg):
        ws_close_event.set()

    # 建立 WebSocket 连接
    headers = {"Authorization": f"Bearer {_API_KEY}"}
    ws = websocket.WebSocketApp(
        WS_URL,
        header=headers,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close,
    )

    ws_thread = threading.Thread(target=ws.run_forever, daemon=True)
    ws_thread.start()

    # 等待 session 配置完成
    if not session_ready.wait(timeout=10):
        ws.keep_running = False
        print("[语音] 会话初始化超时")
        return ""

    if ws_error:
        print(f"[语音] 连接错误: {ws_error[0]}")
        ws.keep_running = False
        return ""

    # 启动麦克风录音线程
    stop_flag = threading.Event()

    def record_thread():
        p = pyaudio.PyAudio()
        try:
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=ASR_SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE,
            )
            while not stop_flag.is_set() and ws.keep_running:
                try:
                    data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
                except Exception:
                    break
                _send(ws, {
                    "type": "input_audio_buffer.append",
                    "audio": base64.b64encode(data).decode(),
                })
            stream.stop_stream()
            stream.close()
        finally:
            p.terminate()

    rec_thread = threading.Thread(target=record_thread, daemon=True)
    rec_thread.start()

    try:
        result = result_queue.get(timeout=120)
        return result
    except queue.Empty:
        print("[语音] 识别超时，未检测到有效语音")
        return ""
    finally:
        stop_flag.set()
        rec_thread.join(timeout=3)
        ws.keep_running = False
        ws_thread.join(timeout=3)


def get_user_answer() -> str:
    """获取用户回答：优先语音输入，失败时 fallback 到键盘输入"""
    print("\n--- 请说出你的回答（识别失败将自动切换键盘输入）---")

    try:
        text = listen_and_transcribe()
        if text:
            print(f"\n[识别结果] {text}")
            return text
    except Exception as e:
        print(f"[语音] 异常: {e}")

    try:
        return input("请输入你的回答: ")
    except EOFError:
        return "quit"
