import { LAppStreamingParameterProvider } from './lappstreamingparameterprovider';

let s_instance: LipSyncBridge | null = null;

/**
 * Singleton bridge between Vue interview page and Live2D lip-sync runtime.
 *
 * Interview.vue -> WebSocket "speaking" handler -> LipSyncBridge.speak(frames)
 * LAppModel   -> LipSyncBridge.getStreamingProvider() -> CubismLipSyncUpdater
 */
export class LipSyncBridge {
  private readonly _provider: LAppStreamingParameterProvider;

  static getInstance(): LipSyncBridge {
    if (!s_instance) {
      s_instance = new LipSyncBridge();
    }
    return s_instance;
  }

  /** Reset singleton (useful during model teardown). */
  static resetInstance(): void {
    s_instance = null;
  }

  private constructor() {
    this._provider = new LAppStreamingParameterProvider();
  }

  /** Returns the IParameterProvider to wire into CubismLipSyncUpdater. */
  getStreamingProvider(): LAppStreamingParameterProvider {
    return this._provider;
  }

  /**
   * Start lip-sync animation with the given volume frames.
   * Called from Interview.vue when a "speaking" WebSocket message arrives.
   */
  speak(frames: number[], frameDurationMs: number = 100): void {
    this._provider.setVolumeFrames(frames, frameDurationMs);
    this._provider.start();
  }

  /** Force-stop any ongoing lip-sync animation. */
  stop(): void {
    this._provider.stop();
  }
}
