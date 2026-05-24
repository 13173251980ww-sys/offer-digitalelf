"""
TTS 语音合成与口型同步模块

通过阿里云 DashScope TTS 服务将文本合成为语音，并通过 WAV 分析生成 Live2D 口型帧数据。

核心链路：
  TTS 合成 WAV → compute_volume_frames() 按 100ms 分片计算 RMS 能量
  → 归一化到 [0, 1] → 前端 LipSyncBridge 驱动 Live2D 嘴部参数

关键依赖：
  - DashScope SDK (Apache 2.0 License) - 阿里云 TTS 语音合成
  - winsound (Windows API) - 本地音频播放
"""

import base64
import math
import struct
import winsound  # Windows 音频 API
from dashscope.audio.tts import SpeechSynthesizer  # 阿里云 TTS (Apache 2.0 License)
from .config import GLOBAL_CONFIG


def _fix_wav_header(audio: bytearray) -> bytes:
    """修正流式 WAV 头中的占位大小"""
    if len(audio) > 44 and audio[0:4] == b"RIFF":
        total = len(audio)
        audio[4:8] = (total - 8).to_bytes(4, "little")
        audio[40:44] = (total - 44).to_bytes(4, "little")
    return bytes(audio)


def _synthesize_raw(text: str, voice: str = None) -> bytes:
    """合成语音，返回原始 WAV 字节"""
    tts_config = GLOBAL_CONFIG.get("aliyun", {})
    model = tts_config.get("tts_model", "sambert-zhichu-v1")
    if voice is None:
        voice = tts_config.get("tts_voice", "zhichu")

    result = SpeechSynthesizer.call(
        model=model,
        text=text,
        format="wav",
        voice=voice,
    )

    raw = result.get_audio_data()
    if not raw:
        raise RuntimeError("TTS 合成失败：未收到音频数据")

    return _fix_wav_header(bytearray(raw))


def synthesize_bytes(text: str, voice: str = None) -> bytes:
    """合成语音，返回 WAV 字节流（用于 Web 传输）"""
    return _synthesize_raw(text, voice)


def synthesize_b64(text: str, voice: str = None) -> str:
    """合成语音，返回 base64 编码字符串"""
    audio_bytes = _synthesize_raw(text, voice)
    return base64.b64encode(audio_bytes).decode("utf-8")


def synthesize_and_play(text: str, voice: str = None):
    """合成语音并直接播放（本地测试用，依赖 winsound）"""
    audio = _synthesize_raw(text, voice)
    winsound.PlaySound(audio, winsound.SND_MEMORY)


def compute_volume_frames(wav_bytes: bytes, frame_duration_ms: int = 100) -> list[float]:
    """解析 WAV 字节流，按固定时长分块计算 RMS 音量，归一化到 [0.0, 1.0]。

    Args:
        wav_bytes: 完整 WAV 文件字节流
        frame_duration_ms: 每帧时长（毫秒），默认 100ms

    Returns:
        归一化音量值列表，长度 = ceil(音频时长 / frame_duration_ms)
    """
    if len(wav_bytes) < 44 or wav_bytes[:4] != b"RIFF":
        raise ValueError("Not a valid WAV file")

    offset = 12
    sample_rate = num_channels = bits_per_sample = 0
    pcm_offset = pcm_size = 0

    while offset < len(wav_bytes) - 8:
        chunk_id = wav_bytes[offset : offset + 4]
        chunk_size = struct.unpack_from("<I", wav_bytes, offset + 4)[0]
        if chunk_id == b"fmt ":
            fmt_data = wav_bytes[offset + 8 : offset + 8 + chunk_size]
            audio_format = struct.unpack_from("<H", fmt_data, 0)[0]
            if audio_format != 1:
                raise ValueError(f"Only linear PCM is supported, got format {audio_format}")
            num_channels = struct.unpack_from("<H", fmt_data, 2)[0]
            sample_rate = struct.unpack_from("<I", fmt_data, 4)[0]
            bits_per_sample = struct.unpack_from("<H", fmt_data, 14)[0]
        elif chunk_id == b"data":
            pcm_offset = offset + 8
            pcm_size = chunk_size
            break
        offset += 8 + chunk_size

    if pcm_offset == 0:
        raise ValueError("No 'data' chunk found in WAV")

    bytes_per_sample = bits_per_sample // 8
    total_samples = pcm_size // (num_channels * bytes_per_sample)
    samples_per_chunk = int(sample_rate * frame_duration_ms / 1000)

    if samples_per_chunk <= 0:
        raise ValueError("frame_duration_ms too short for the sample rate")

    frames: list[float] = []
    max_rms = 0.0

    for chunk_start in range(0, total_samples, samples_per_chunk):
        chunk_end = min(chunk_start + samples_per_chunk, total_samples)
        rms = 0.0
        count = 0
        for sample_idx in range(chunk_start, chunk_end):
            byte_offset = pcm_offset + sample_idx * num_channels * bytes_per_sample
            if bits_per_sample == 16:
                s = struct.unpack_from("<h", wav_bytes, byte_offset)[0] / 32768.0
            elif bits_per_sample == 8:
                s = (wav_bytes[byte_offset] - 128) / 128.0
            else:
                s = 0.0
            rms += s * s
            count += 1
        rms = math.sqrt(rms / count) if count > 0 else 0.0
        frames.append(rms)
        if rms > max_rms:
            max_rms = rms

    if max_rms > 0.0:
        frames = [min(f / max_rms, 1.0) for f in frames]

    return frames
