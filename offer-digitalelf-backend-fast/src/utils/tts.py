import winsound
from dashscope.audio.tts import SpeechSynthesizer
from .config import GLOBAL_CONFIG


def synthesize_and_play(text: str, voice: str = None):
    """合成语音并直接播放，不落盘"""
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

    # 修正流式 WAV 头中的占位大小
    audio = bytearray(raw)
    if len(audio) > 44 and audio[0:4] == b"RIFF":
        total = len(audio)
        audio[4:8] = (total - 8).to_bytes(4, "little")
        audio[40:44] = (total - 44).to_bytes(4, "little")

    winsound.PlaySound(bytes(audio), winsound.SND_MEMORY)
