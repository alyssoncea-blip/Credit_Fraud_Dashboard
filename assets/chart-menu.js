document.addEventListener('DOMContentLoaded', function () {
  // === Chart Menu: three-dots interaction ===
  const menuBtns = document.querySelectorAll('.chart-menu-btn');

  menuBtns.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      const dropdown = this.parentElement.querySelector('.chart-menu-dropdown');
      const wasOpen = dropdown.classList.contains('open');

      // Close all open dropdowns first
      document.querySelectorAll('.chart-menu-dropdown.open').forEach(function (d) {
        d.classList.remove('open');
      });

      // Toggle current
      if (!wasOpen) {
        dropdown.classList.add('open');
      }
    });
  });

  // Close dropdown when clicking elsewhere
  document.addEventListener('click', function () {
    document.querySelectorAll('.chart-menu-dropdown.open').forEach(function (d) {
      d.classList.remove('open');
    });
  });

  // Handle menu item clicks
  document.addEventListener('click', function (e) {
    const item = e.target.closest('.chart-menu-item');
    if (!item) return;

    const action = item.getAttribute('data-action');
    const graphId = item.getAttribute('data-graph');
    const graphEl = document.getElementById(graphId);
    if (!graphEl) return;

    // Get the Plotly graph element (it's a div containing the plotly.js figure)
    const plotlyDiv = graphEl.closest('[data-plotly]');
    // The actual plotly graph div has class 'js-plotly-plot'
    const plotlyContainer = graphEl.querySelector('.js-plotly-plot');

    if (!plotlyContainer) return;

    switch (action) {
      case 'reset-axes':
        Plotly.relayout(plotlyContainer, {
          'xaxis.autorange': true,
          'yaxis.autorange': true,
        }).catch(function () {});
        // For subplots, reset all axes
        try {
          const layout = plotlyContainer._fullLayout;
          if (layout) {
            const updates = {};
            Object.keys(layout).forEach(function (key) {
              if (key.indexOf('axis') >= 0) {
                updates[key + '.autorange'] = true;
              }
            });
            Plotly.relayout(plotlyContainer, updates).catch(function () {});
          }
        } catch (err) {}
        break;

      case 'export-png':
        Plotly.downloadImage(plotlyContainer, {
          format: 'png',
          width: 1920,
          height: 1080,
          filename: graphId.replace('chart-', 'dashboard-'),
        }).catch(function () {});
        break;

      case 'auto-scale':
        Plotly.relayout(plotlyContainer, {
          'xaxis.autorange': true,
          'yaxis.autorange': true,
        }).catch(function () {});
        try {
          const layout = plotlyContainer._fullLayout;
          if (layout) {
            const updates = {};
            Object.keys(layout).forEach(function (key) {
              if (key.indexOf('axis') >= 0) {
                updates[key + '.autorange'] = true;
              }
            });
            Plotly.relayout(plotlyContainer, updates).catch(function () {});
          }
        } catch (err) {}
        break;
    }

    // Close dropdown
    dropdown = item.parentElement;
    if (dropdown) dropdown.classList.remove('open');
  });
});
