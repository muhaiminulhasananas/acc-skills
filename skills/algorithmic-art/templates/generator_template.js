/**
 * P5.JS GENERATIVE ART — STRUCTURE AND PRINCIPLES
 *
 * This file shows STRUCTURE and PRINCIPLES for p5.js generative art.
 * It does NOT prescribe what art to create.
 *
 * The algorithmic philosophy guides WHAT gets built.
 * These principles guide HOW to build it well.
 */

// ── 1. PARAMETER ORGANIZATION ──
// Keep all tunable parameters in one object, seed included.
// One object makes it easy to connect UI controls, reset to defaults,
// and serialize a configuration.

let params = {
    seed: 12345,
    // Add parameters that match YOUR algorithm:
    // - Counts: how many elements (particles, circles, branches)
    // - Scales: size, speed, spacing
    // - Probabilities: likelihood of events
    // - Angles: rotation, direction
    // - Ratios: proportions between parts
    // - Thresholds: when behavior changes
    // - Colors: palette array with roles
};

// ── 2. SEEDED RANDOMNESS (required for reproducibility) ──
// ALWAYS seed before generating. Same seed, identical output.

function initializeSeed(seed) {
    randomSeed(seed);
    noiseSeed(seed);
}

// ── 3. P5.JS LIFECYCLE ──

function setup() {
    createCanvas(1000, 1000);
    initializeSeed(params.seed);
    // Initialize the system: arrays, grids, starting states.
    // Static art: generate here, then call noLoop().
    // Animated art: let draw() keep running.
}

function draw() {
    // Static: empty, or a single render pass.
    // Animated: update the system one frame at a time.
    // User-triggered: noLoop() by default, redraw() on change.
}

// ── 4. CLASS STRUCTURE (when the system has entities) ──
// One class per entity type: particles, agents, cells, nodes.
// Keep update logic separate from display logic.

class Entity {
    constructor() {
        // Seeded random() calls are deterministic here.
    }
    update() {
        // Physics, behavior rules, neighbor interaction.
    }
    display() {
        // Rendering only. No state changes here.
    }
}

// ── 5. PERFORMANCE ──
// - Pre-calculate what can be pre-calculated.
// - Limit expensive calls (sqrt, trig) inside tight loops.
// - Use spatial hashing when many entities interact.
// - Aim for 60fps when animated; reduce counts before shipping a lagging piece.

// ── 6. UTILITIES ──

function hexToRgb(hex) {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
        r: parseInt(result[1], 16),
        g: parseInt(result[2], 16),
        b: parseInt(result[3], 16)
    } : null;
}

function colorFromPalette(index) {
    return params.colorPalette[index % params.colorPalette.length];
}

function mapRange(value, inMin, inMax, outMin, outMax) {
    return outMin + (outMax - outMin) * ((value - inMin) / (inMax - inMin));
}

function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

function wrapAround(value, max) {
    if (value < 0) return max;
    if (value > max) return 0;
    return value;
}

function getNoiseValue(x, y, scale = 0.01) {
    return noise(x * scale, y * scale);
}

function vectorFromAngle(angle, magnitude = 1) {
    return createVector(cos(angle), sin(angle)).mult(magnitude);
}

// Trails: fade the ground with a translucent fill instead of clearing it.
function fadeBackground(opacity) {
    fill(250, 249, 245, opacity);
    noStroke();
    rect(0, 0, width, height);
}

// ── 7. PARAMETER UPDATES (connect to UI) ──

function updateParameter(paramName, value) {
    params[paramName] = value;
    // Some parameters update live; others need full regeneration.
    // Decide per parameter and say which in a comment.
}

function regenerate() {
    initializeSeed(params.seed);
    // Rebuild the system from the current params.
}

// ── 8. EXPORT ──

function exportImage() {
    saveCanvas('generative-art-' + params.seed, 'png');
}

// ── REMEMBER ──
// These are TOOLS and PRINCIPLES, not a recipe.
// The philosophy decides WHAT gets created.
// This structure helps create it WELL:
// clean code, parameterized for exploration,
// seeded for reproducibility, performant in the browser.
