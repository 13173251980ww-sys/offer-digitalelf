import base64
import winsound
from dashscope.audio.tts import SpeechSynthesizer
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
