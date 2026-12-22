/* Small standalone maths module. Works in browser and Node tests. */
(function (root) {
  "use strict";

  function convertTwist(value, unit, nominalCount, countType) {
    if (!Number.isFinite(value) || value < 0) {
      throw new Error("Enter a non-negative finite twist value.");
    }
    if (unit !== "TPI" && unit !== "TPM") {
      throw new Error("Select a supported twist unit.");
    }
    // One inch is exactly 0.0254 metres.
    const tpi = unit === "TPM" ? value * 0.0254 : value;
    const tpm = tpi / 0.0254;
    // Illustrative conventional cotton twist multiplier for Ne only.
    const tm = countType === "Ne" && nominalCount > 0
      ? tpi / Math.sqrt(nominalCount)
      : null;
    return { tpi, tpm, tm };
  }

  function summary(values) {
    const n = values.length;
    if (n === 0) return { average:null, sd:null, cv:null, min:null, max:null, range:null };
    const average = values.reduce((sum, value) => sum + value, 0) / n;
    const variance = n > 1
      ? values.reduce((sum, value) => sum + (value - average) ** 2, 0) / (n - 1)
      : null;
    const sd = variance === null ? null : Math.sqrt(variance);
    const min = Math.min(...values);
    const max = Math.max(...values);
    return { average, sd, cv: sd === null || average === 0 ? null : sd / average * 100, min, max, range:max-min };
  }

  function format(value) {
    return value === null || !Number.isFinite(value) ? "—" : value.toFixed(2);
  }

  const api = { convertTwist, summary, format };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TwistMath = api;
})(typeof window !== "undefined" ? window : globalThis);
