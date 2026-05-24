"""
实时面部表情分析模块

通过 OpenCV 采集摄像头画面，每 3 秒截取一帧发送给 Qwen3-VL 多模态模型进行表情分析。
分析结果存入时间线，通过 WebSocket 实时推送情绪变化给前端展示。

关键依赖：
  - OpenCV / opencv-python (Apache 2.0 License) - 摄像头采集与画面预览
  - Qwen3-VL (阿里云 DashScope) - 多模态视觉表情识别
"""

import json
import base64
import threading
import time
import os
from collections import Counter

from ..agents.emotion_analyze_agent import EmotionAnalyzeAgent

API_KEY = os.getenv("DASHSCOPE_API_KEY")

_EMOTION_ANALYZER_INSTANCE = None
_INSTANCE_LOCK = threading.Lock()


def _position_window_bottom_right(window_name: str, width: int, height: int, margin: int = 30):
    """将 OpenCV 窗口移动到屏幕右下角"""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        screen_w = user32.GetSystemMetrics(0)
        screen_h = user32.GetSystemMetrics(1)
        import cv2
        cv2.moveWindow(window_name, screen_w - width - margin, screen_h - height - margin - 40)
    except Exception:
        pass  # 非 Windows 或获取屏幕尺寸失败则忽略


def get_emotion_analyzer() -> "EmotionAnalyzer":
    """获取全局单例 EmotionAnalyzer"""
    global _EMOTION_ANALYZER_INSTANCE
    with _INSTANCE_LOCK:
        if _EMOTION_ANALYZER_INSTANCE is None:
            _EMOTION_ANALYZER_INSTANCE = EmotionAnalyzer()
        return _EMOTION_ANALYZER_INSTANCE


class EmotionAnalyzer:
    """贯穿面试全程的实时表情分析器 —— 摄像头采集 + EmotionAnalyzeAgent 分析"""

    def __init__(self):
        self._agent = None
        self._camera_thread = None
        self._active = False
        self._error = None  # camera error reason, exposed via error property

        self._timeline: list[dict] = []
        self._timeline_lock = threading.Lock()

        self._last_trigger = 0.0
        self._trigger_interval = 3.0  # 每 3 秒触发一次分析

    # ── 生命周期 ──────────────────────────────────────────

    def start(self):
        """启动摄像头采集线程 + VL Agent"""
        if self._active:
            return

        if not API_KEY:
            self._error = "DASHSCOPE_API_KEY 未设置"
            print(f"[EmotionAnalyzer] {self._error}，跳过启动")
            return

        self._agent = EmotionAnalyzeAgent()
        self._error = None

        self._active = True
        self._camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self._camera_thread.start()

        print("[EmotionAnalyzer] 表情分析已启动 (Qwen-VL HTTP)")

    @property
    def error(self) -> str | None:
        """摄像头启动失败原因，正常时为 None"""
        return self._error

    def stop(self) -> dict:
        """关闭摄像头，返回完整情绪摘要"""
        self._active = False

        if self._camera_thread and self._camera_thread.is_alive():
            self._camera_thread.join(timeout=3)

        summary = self.get_summary()
        print(f"[EmotionAnalyzer] 表情分析已关闭，共收集 {len(self._timeline)} 条情绪记录")
        return summary

    def is_running(self) -> bool:
        return self._active

    # ── 数据查询 ──────────────────────────────────────────

    def query_recent(self, seconds: float = 30) -> dict:
        """查询最近 N 秒的情绪数据"""
        with self._timeline_lock:
            if not self._timeline:
                return {}

            now = time.time()
            recent = [e for e in self._timeline if now - e.get("timestamp", 0) <= seconds]

            if not recent:
                return {}

            return self._aggregate(recent)

    def get_full_timeline(self) -> list[dict]:
        with self._timeline_lock:
            return list(self._timeline)

    def get_summary(self) -> dict:
        """获取整个面试过程的情绪摘要"""
        with self._timeline_lock:
            if not self._timeline:
                return {}
            return self._aggregate(self._timeline)

    # ── 内部方法 ──────────────────────────────────────────

    def _aggregate(self, entries: list[dict]) -> dict:
        """从一组情绪条目中聚合出摘要"""
        emotions = [e.get("emotion", "未知") for e in entries]
        confidences = [e.get("confidence", 0) for e in entries]
        nervousness = [e.get("nervousness_level", 0) for e in entries]
        confidence_vals = [e.get("confidence_level", 0) for e in entries]
        engagements = [e.get("engagement_level", 0) for e in entries]

        counter = Counter(emotions)
        total = len(emotions)
        distribution = {k: round(v / total, 2) for k, v in counter.most_common()}

        return {
            "overall_dominant_emotion": counter.most_common(1)[0][0] if counter else "未知",
            "emotion_distribution": distribution,
            "avg_nervousness": round(sum(nervousness) / len(nervousness), 2) if nervousness else 0,
            "avg_confidence": round(sum(confidence_vals) / len(confidence_vals), 2) if confidence_vals else 0,
            "avg_engagement": round(sum(engagements) / len(engagements), 2) if engagements else 0,
            "full_timeline": list(entries),
        }

    def _camera_loop(self):
        """摄像头采集线程：采集帧 → Agent.invoke_with_image 分析"""
        try:
            import cv2
        except ModuleNotFoundError:
            self._error = "cv2 (opencv-python) 未安装，无法打开摄像头"
            print(f"[EmotionAnalyzer] {self._error}")
            self._active = False
            return

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self._error = "无法打开摄像头 — 请检查摄像头是否被其他应用占用，或 Windows 隐私设置是否允许桌面应用访问摄像头"
            print(f"[EmotionAnalyzer] {self._error}")
            self._active = False
            return

        self._error = None
        print("[EmotionAnalyzer] 摄像头已启动 (~5fps, 640x480)")

        preview_window = "面试表情分析 - 摄像头预览"
        cv2.namedWindow(preview_window, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(preview_window, 640, 480)
        _position_window_bottom_right(preview_window, 640, 480)

        try:
            while self._active:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.1)
                    continue

                frame = cv2.resize(frame, (640, 480))
                _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                image_b64 = base64.b64encode(buffer.tobytes()).decode("utf-8")

                cv2.imshow(preview_window, frame)
                cv2.waitKey(1)

                now = time.time()
                if now - self._last_trigger >= self._trigger_interval:
                    self._last_trigger = now
                    image_url = f"data:image/jpeg;base64,{image_b64}"
                    self._analyze_frame(image_url)

                time.sleep(0.15)
        finally:
            cap.release()
            cv2.destroyWindow(preview_window)
            print("[EmotionAnalyzer] 摄像头已释放")

    def _analyze_frame(self, image_url: str):
        """用 EmotionAnalyzeAgent.invoke_with_image 分析单帧表情，结果追加到时间线"""
        try:
            text = self._agent.invoke_with_image("请分析图片中人物的面部表情和情绪状态", image_url)
            parsed = json.loads(text)

            entry = {
                "timestamp": time.time(),
                "emotion": parsed.get("emotion", "未知"),
                "confidence": float(parsed.get("confidence", 0)),
                "nervousness_level": float(parsed.get("nervousness_level", 0)),
                "confidence_level": float(parsed.get("confidence_level", 0)),
                "engagement_level": float(parsed.get("engagement_level", 0)),
            }

            with self._timeline_lock:
                self._timeline.append(entry)

            print(
                f"[表情分析] 情绪={entry['emotion']} "
                f"自信={entry['confidence_level']:.2f} "
                f"紧张={entry['nervousness_level']:.2f} "
                f"参与={entry['engagement_level']:.2f}"
            )
        except Exception as e:
            print(f"[EmotionAnalyzer] 分析失败: {e}")
