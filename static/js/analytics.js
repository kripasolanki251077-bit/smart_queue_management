const dailyCanvas = document.getElementById("chart-daily");
if (dailyCanvas && window.Chart) {
  Chart.defaults.font.family = '"Outfit", "Segoe UI", sans-serif';
  Chart.defaults.color = "#5c6e80";
  Chart.defaults.plugins.legend.labels.boxWidth = 12;
  const blue = "#1d5c96";
  const teal = "#1a7f7a";
  const sand = "#b5813d";
  const charts = {};

  function bars(canvas, labels, values, color) {
    return new Chart(canvas, {
      type: "bar",
      data: { labels, datasets: [{ data: values, backgroundColor: color, borderRadius: 4 }] },
      options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
    });
  }

  function draw(data) {
    document.getElementById("analytics-status").textContent = "Figures are read from the clinic database.";
    if (!charts.daily) {
      charts.daily = bars(dailyCanvas, data.daily.labels, data.daily.values, blue);
      charts.status = new Chart(document.getElementById("chart-status"), {
        type: "doughnut",
        data: {
          labels: ["Completed", "Waiting or serving", "Skipped or cancelled"],
          datasets: [{ data: [data.status.completed, data.status.pending, data.status.closed_other], backgroundColor: [teal, blue, sand] }],
        },
        options: { plugins: { legend: { position: "bottom" } } },
      });
      charts.dept = bars(document.getElementById("chart-dept"), data.departments.labels, data.departments.values, teal);
      charts.wait = bars(document.getElementById("chart-wait"), data.waits.labels, data.waits.values, blue);
      charts.trend = new Chart(document.getElementById("chart-trend"), {
        type: "line",
        data: {
          labels: data.trend.labels,
          datasets: [{ label: "Average wait (min)", data: data.trend.values, borderColor: teal, backgroundColor: "rgba(26,127,122,0.12)", fill: true, tension: 0.25 }],
        },
        options: { scales: { y: { beginAtZero: true } } },
      });
      return;
    }
    charts.daily.data.labels = data.daily.labels;
    charts.daily.data.datasets[0].data = data.daily.values;
    charts.status.data.datasets[0].data = [data.status.completed, data.status.pending, data.status.closed_other];
    charts.dept.data.datasets[0].data = data.departments.values;
    charts.wait.data.datasets[0].data = data.waits.values;
    charts.trend.data.datasets[0].data = data.trend.values;
    Object.values(charts).forEach((chart) => chart.update());
  }

  async function refresh() {
    const response = await fetch("/admin/api/analytics");
    if (response.status === 401) {
      window.location = "/admin/login";
      return;
    }
    draw(await response.json());
  }

  refresh().catch(() => {
    document.getElementById("analytics-status").textContent = "The charts could not be loaded.";
  });
  if (window.io) {
    const socket = io();
    socket.on("queue_changed", refresh);
  }
}
