import { IParameterProvider } from '@framework/motion/iparameterprovider';

/**
 * IParameterProvider that reads volume values from a pre-computed frame array.
 *
 * Frames are injected externally via setVolumeFrames() and playback is
 * controlled by start()/stop(). Timing is driven by performance.now() so it
 * stays accurate across frame-rate fluctuations and tab visibility changes.
 */
export class LAppStreamingParameterProvider extends IParameterProvider {
  private _frames: number[];
  private _frameDurationMs: number;
  private _startTime: number;
  private _playing: boolean;
  private _lastValue: number;

  constructor() {
    super();
    this._frames = [];
    this._frameDurationMs = 100;
    this._startTime = 0;
    this._playing = false;
    this._lastValue = 0.0;
  }

  /** Inject volume frames. Does not start playback. */
  setVolumeFrames(frames: number[], frameDurationMs: number = 100): void {
    this._frames = frames;
    this._frameDurationMs = frameDurationMs;
  }

  /** Begin or restart playback from frame 0. */
  start(): void {
    this._startTime = performance.now();
    this._playing = true;
    this._lastValue = 0.0;
  }

  /** Stop playback and reset mouth to closed. */
  stop(): void {
    this._playing = false;
    this._lastValue = 0.0;
  }

  /**
   * Called every frame by CubismLipSyncUpdater.onLateUpdate().
   * Advances the internal playback clock against performance.now().
   */
  update(_deltaTimeSeconds?: number): boolean {
    if (!this._playing || this._frames.length === 0) {
      this._lastValue = 0.0;
      return false;
    }

    const elapsedMs = performance.now() - this._startTime;
    const frameIndex = Math.floor(elapsedMs / this._frameDurationMs);

    if (frameIndex >= this._frames.length) {
      this._playing = false;
      this._lastValue = 0.0;
      return false;
    }

    const value = this._frames[frameIndex];
    this._lastValue = Math.min(Math.max(value, 0.0), 1.0);
    return true;
  }

  getParameter(): number {
    return this._lastValue;
  }
}
