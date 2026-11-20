"""
SWARAM // SonarGrid HTML5 Canvas Engine Module.
Port of 21st.dev SonarGrid interactive radar engine with two-pass batch rendering and dynamic physics.
"""

from typing import Any
import streamlit.components.v1 as components

SONAR_GRID_HTML_TEMPLATE = r"""
<script>
(function() {
    function initSonarGrid() {
        var win, doc;
        try {
            win = window.parent || window;
            doc = win.document || document;
        } catch (e) {
            win = window;
            doc = window.document;
        }

        if (!doc || !doc.body) {
            setTimeout(initSonarGrid, 40);
            return;
        }

        // 1. Cleanup existing engine & listeners if already running
        if (win.__SWARAM_SONAR_CLEANUP__) {
            try {
                win.__SWARAM_SONAR_CLEANUP__();
            } catch (err) {
                console.warn("[SonarGrid] Cleanup previous instance warning:", err);
            }
        }

        var staleCanvas = doc.getElementById("swaram-sonar-canvas");
        if (staleCanvas) {
            staleCanvas.remove();
        }

        // 2. Mount full-viewport canvas onto window.parent.document.body
        var canvas = doc.createElement("canvas");
        canvas.id = "swaram-sonar-canvas";
        canvas.style.position = "fixed";
        canvas.style.inset = "0";
        canvas.style.width = "100vw";
        canvas.style.height = "100vh";
        canvas.style.zIndex = "0";
        canvas.style.pointerEvents = "none";
        canvas.style.backgroundColor = "__BG_COLOR__";
        doc.body.prepend(canvas);

        var ctx = canvas.getContext("2d");
        if (!ctx) return;

        // 3. Dynamic 21st.dev SonarGrid Parameters
        var spacing = __SPACING__;
        var dotRadius = 1.4;
        var baseOpacity = __BASE_OPACITY__;
        var color = "__DOT_COLOR__";
        var pingEvery = __PING_EVERY__;
        var speed = __SPEED__;
        var ringWidth = 90;
        var amplitude = __AMPLITUDE__;
        var interactive = __INTERACTIVE__;
        var maxRings = 6;
        var seedPing = true;
        var pingArea = [0.15, 0.2, 0.85, 0.8];

        function hexToRgb(hex) {
            var m = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
            return m ? {
                r: parseInt(m[1], 16),
                g: parseInt(m[2], 16),
                b: parseInt(m[3], 16)
            } : { r: 99, g: 102, b: 241 };
        }
        var rgb = hexToRgb(color);

        var width = win.innerWidth || 1920;
        var height = win.innerHeight || 1080;
        var dots = [];

        function resize() {
            width = win.innerWidth || 1920;
            height = win.innerHeight || 1080;
            var dpr = win.devicePixelRatio || 1;
            canvas.width = Math.floor(width * dpr);
            canvas.height = Math.floor(height * dpr);
            canvas.style.width = width + "px";
            canvas.style.height = height + "px";
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.scale(dpr, dpr);

            dots = [];
            var startX = (width % spacing) / 2;
            var startY = (height % spacing) / 2;
            for (var x = startX; x < width; x += spacing) {
                for (var y = startY; y < height; y += spacing) {
                    dots.push({ x: x, y: y });
                }
            }
        }
        resize();

        // 4. Rings & Physics
        var rings = [];

        function addRing(x, y, initialRadius) {
            if (initialRadius === undefined) initialRadius = 0;
            if (rings.length >= maxRings) {
                rings.shift();
            }
            var maxRadius = Math.max(
                Math.hypot(x, y),
                Math.hypot(width - x, y),
                Math.hypot(x, height - y),
                Math.hypot(width - x, height - y)
            ) + ringWidth;

            var fade = initialRadius > 0 ? Math.max(0, 1 - initialRadius / maxRadius) : 1;
            rings.push({
                x: x,
                y: y,
                radius: initialRadius,
                maxRadius: maxRadius,
                fade: fade
            });
        }

        // Seed one initial ring mid-expansion on first paint
        if (seedPing) {
            var seedX = width * 0.5;
            var seedY = height * 0.45;
            var seedMax = Math.max(
                Math.hypot(seedX, seedY),
                Math.hypot(width - seedX, seedY),
                Math.hypot(seedX, height - seedY),
                Math.hypot(width - seedX, height - seedY)
            ) + ringWidth;
            var seedRadius = Math.min(Math.min(width, height) * 0.35, seedMax * 0.35);
            addRing(seedX, seedY, seedRadius);
        }

        // 5. Two-Pass Render Engine
        var lastTime = performance.now();
        var pingAccumulator = 0;
        var rafId = null;

        function render(now) {
            rafId = requestAnimationFrame(render);

            var dt = Math.min((now - lastTime) / 1000, 0.1);
            lastTime = now;

            // Auto-ping timer
            if (pingEvery > 0) {
                pingAccumulator += dt;
                if (pingAccumulator >= pingEvery) {
                    pingAccumulator = 0;
                    if (rings.length < maxRings) {
                        var minX = pingArea[0] * width;
                        var maxX = pingArea[2] * width;
                        var minY = pingArea[1] * height;
                        var maxY = pingArea[3] * height;
                        var px = minX + Math.random() * (maxX - minX);
                        var py = minY + Math.random() * (maxY - minY);
                        addRing(px, py);
                    }
                }
            }

            // Update rings
            for (var i = rings.length - 1; i >= 0; i--) {
                var r = rings[i];
                r.radius += speed * dt;
                r.fade = Math.max(0, 1 - r.radius / r.maxRadius);
                if (r.radius - ringWidth > r.maxRadius || r.fade <= 0) {
                    rings.splice(i, 1);
                }
            }

            ctx.clearRect(0, 0, width, height);

            // Pass 1: Batch all resting dots (energy < 0.01) into a single beginPath / fill pass
            ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + baseOpacity + ")";
            ctx.beginPath();
            var activeDots = [];
            var numRings = rings.length;

            for (var j = 0; j < dots.length; j++) {
                var dot = dots[j];
                var energy = 0;

                for (var k = 0; k < numRings; k++) {
                    var ring = rings[k];
                    var dx = dot.x - ring.x;
                    var dy = dot.y - ring.y;
                    var maxReach = ring.radius + ringWidth;
                    if (Math.abs(dx) > maxReach || Math.abs(dy) > maxReach) continue;

                    var d = Math.hypot(dx, dy);
                    var diff = Math.abs(d - ring.radius);
                    if (diff < ringWidth) {
                        var t = 1 - diff / ringWidth;
                        var val = t * t * (3 - 2 * t) * ring.fade;
                        if (val > energy) {
                            energy = val;
                        }
                    }
                }

                if (energy < 0.01) {
                    ctx.moveTo(dot.x + dotRadius, dot.y);
                    ctx.arc(dot.x, dot.y, dotRadius, 0, Math.PI * 2);
                } else {
                    activeDots.push({ x: dot.x, y: dot.y, energy: energy });
                }
            }
            ctx.fill();

            // Pass 2: Render active wavefront dots with smoothstep scaling and opacity
            for (var m = 0; m < activeDots.length; m++) {
                var ad = activeDots[m];
                var curRadius = dotRadius * (1 + amplitude * ad.energy);
                var curOpacity = baseOpacity + (1 - baseOpacity) * ad.energy;
                ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + curOpacity + ")";
                ctx.beginPath();
                ctx.arc(ad.x, ad.y, curRadius, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        // 6. Lifecycle & Events
        function handlePointerDown(e) {
            if (!interactive) return;
            addRing(e.clientX, e.clientY);
        }
        doc.addEventListener("pointerdown", handlePointerDown, { passive: true });

        var resizeObserver = null;
        if (typeof win.ResizeObserver !== "undefined") {
            resizeObserver = new win.ResizeObserver(function() {
                resize();
            });
            try {
                resizeObserver.observe(doc.body);
            } catch (err) {}
        }
        win.addEventListener("resize", resize);

        var motionQuery = typeof win.matchMedia === "function" ? win.matchMedia("(prefers-reduced-motion: reduce)") : null;

        function handleReducedMotion() {
            if (motionQuery && motionQuery.matches) {
                if (rafId) {
                    cancelAnimationFrame(rafId);
                    rafId = null;
                }
                ctx.clearRect(0, 0, width, height);
                ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + baseOpacity + ")";
                ctx.beginPath();
                for (var i = 0; i < dots.length; i++) {
                    ctx.moveTo(dots[i].x + dotRadius, dots[i].y);
                    ctx.arc(dots[i].x, dots[i].y, dotRadius, 0, Math.PI * 2);
                }
                ctx.fill();
            } else {
                lastTime = performance.now();
                if (!rafId) {
                    rafId = requestAnimationFrame(render);
                }
            }
        }

        if (motionQuery) {
            if (typeof motionQuery.addEventListener === "function") {
                motionQuery.addEventListener("change", handleReducedMotion);
            } else if (typeof motionQuery.addListener === "function") {
                motionQuery.addListener(handleReducedMotion);
            }
        }

        function handleVisibilityChange() {
            if (doc.hidden) {
                if (rafId) {
                    cancelAnimationFrame(rafId);
                    rafId = null;
                }
            } else {
                lastTime = performance.now();
                if (!rafId && (!motionQuery || !motionQuery.matches)) {
                    rafId = requestAnimationFrame(render);
                }
            }
        }
        doc.addEventListener("visibilitychange", handleVisibilityChange);

        function cleanup() {
            if (rafId) {
                cancelAnimationFrame(rafId);
                rafId = null;
            }
            doc.removeEventListener("pointerdown", handlePointerDown);
            doc.removeEventListener("visibilitychange", handleVisibilityChange);
            win.removeEventListener("resize", resize);
            if (resizeObserver) {
                try {
                    resizeObserver.disconnect();
                } catch (err) {}
                resizeObserver = null;
            }
            if (motionQuery) {
                if (typeof motionQuery.removeEventListener === "function") {
                    motionQuery.removeEventListener("change", handleReducedMotion);
                } else if (typeof motionQuery.removeListener === "function") {
                    motionQuery.removeListener(handleReducedMotion);
                }
            }
            var el = doc.getElementById("swaram-sonar-canvas");
            if (el) {
                el.remove();
            }
        }

        win.__SWARAM_SONAR_CLEANUP__ = cleanup;
        win.addEventListener("unload", cleanup);

        if (!motionQuery || !motionQuery.matches) {
            rafId = requestAnimationFrame(render);
        } else {
            handleReducedMotion();
        }
    }

    initSonarGrid();
})();
</script>
"""

# Default static HTML for backward compatibility
SONAR_GRID_HTML = (
    SONAR_GRID_HTML_TEMPLATE
    .replace("__BG_COLOR__", "#0B0C10")
    .replace("__DOT_COLOR__", "#FACC15")
    .replace("__SPACING__", "26")
    .replace("__SPEED__", "260")
    .replace("__AMPLITUDE__", "2.2")
    .replace("__PING_EVERY__", "2.4")
    .replace("__BASE_OPACITY__", "0.18")
    .replace("__INTERACTIVE__", "true")
)


def render_sonar_grid(
    bg_color: str = "#0B0C10",
    dot_color: str = "#FACC15",
    spacing: int = 26,
    speed: float = 260.0,
    amplitude: float = 2.2,
    ping_every: float = 2.4,
    base_opacity: float = 0.18,
    interactive: bool = True,
    **kwargs: Any,
) -> None:
    """
    Mount and run the 21st.dev SonarGrid HTML5 canvas engine onto parent DOM
    with dynamic physics and theme palette parameters.
    """
    html_code = (
        SONAR_GRID_HTML_TEMPLATE
        .replace("__BG_COLOR__", str(bg_color))
        .replace("__DOT_COLOR__", str(dot_color))
        .replace("__SPACING__", str(int(spacing)))
        .replace("__SPEED__", str(float(speed)))
        .replace("__AMPLITUDE__", str(float(amplitude)))
        .replace("__PING_EVERY__", str(float(ping_every)))
        .replace("__BASE_OPACITY__", str(float(base_opacity)))
        .replace("__INTERACTIVE__", "true" if interactive else "false")
    )
    components.html(html_code, height=0, width=0)


# Backward-compatible alias
inject_sonar_grid = render_sonar_grid
