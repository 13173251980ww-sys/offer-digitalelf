import { describe, expect, it } from "vitest";
import { getWindowOptions } from "../electron/window-options.js";

describe("electron window options", () => {
  it("uses fixed 1440x900 window", () => {
    const options = getWindowOptions();

    expect(options.width).toBe(1440);
    expect(options.height).toBe(900);
    expect(options.resizable).toBe(false);
  });
});
