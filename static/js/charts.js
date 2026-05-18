/**
 * Sharp Chart.js rendering for retina / high-DPI displays.
 * Prevents blurry graphs when CSS size differs from canvas resolution.
 */
(function () {
  if (typeof Chart === 'undefined') return;

  const dpr = Math.min(Math.max(window.devicePixelRatio || 1, 2), 3);

  Chart.defaults.responsive = true;
  Chart.defaults.maintainAspectRatio = false;
  Chart.defaults.devicePixelRatio = dpr;
  Chart.defaults.font = {
    family: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    size: 13,
  };

  const registry = [];

  window.createSharpChart = function (canvas, config) {
    const el = typeof canvas === 'string' ? document.getElementById(canvas) : canvas;
    if (!el) return null;

    const chart = new Chart(el, {
      ...config,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        devicePixelRatio: dpr,
        ...(config.options || {}),
      },
    });

    registry.push(chart);
    return chart;
  };

  function resizeAll() {
    registry.forEach((chart) => {
      try {
        chart.resize();
      } catch (e) {
        /* chart may be destroyed */
      }
    });
  }

  window.addEventListener('resize', () => {
    clearTimeout(window._chartResizeTimer);
    window._chartResizeTimer = setTimeout(resizeAll, 120);
  });

  window.addEventListener('load', () => {
    setTimeout(resizeAll, 50);
  });
})();
