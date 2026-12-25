/* Small standalone maths module. Works in browser and Node tests. */
(function (root) {
"use strict";

// ========================================
// 1. TPI / TPM CONVERSION
// ========================================

  function convertTwist(value, unit) {
    if (!Number.isFinite(value) || value < 0) {
        throw new Error("Enter a valid non-negative twist value.");
    }

    const tpi = value;
    const tpm = value / 0.0254;

    return { tpi, tpm };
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
