const form = document.getElementById("benchmark-form");
const runButton = document.getElementById("run-button");
const errorBox = document.getElementById("error-message");
const scenarioInput = document.getElementById("scenario-input");
const sizeInput = document.getElementById("size-input");
const tableBody = document.querySelector("#result-table tbody");
const resultMeta = document.getElementById("result-meta");
const previewFullInput = document.getElementById("preview-full");
const previewBeforeBody = document.querySelector("#preview-before tbody");
const previewAfterBody = document.querySelector("#preview-after tbody");
const amountQuery = document.getElementById("amount-query");
const searchButton = document.getElementById("search-button");
const searchError = document.getElementById("search-error");
const searchMeta = document.getElementById("search-meta");
const searchWrap = document.getElementById("search-wrap");
const searchTableBody = document.querySelector("#search-table tbody");
const chart = document.getElementById("chart");
let lastPreview = null;
const algorithmInputs = [
	document.getElementById("algo-iterative"),
	document.getElementById("algo-recursive"),
];
const maxSize = Number(document.body.dataset.maxSize) || 10000;
const maxSizes = Number(document.body.dataset.maxSizes) || 100;

const SCENARIO_LABELS = {
	random: "Acak",
	sorted_asc: "Menaik",
	sorted_desc: "Menurun",
	nearly_sorted: "Hampir terurut",
};

const COLORS = {
	iterative: "#2563eb",
	recursive: "#d9485f",
};

const LABELS = {
	iterative: "Iteratif",
	recursive: "Rekursif",
};

const history = {
	iterative: new Map(),
	recursive: new Map(),
};

function showError(message) {
	errorBox.textContent = message;
	errorBox.hidden = false;
}

function clearError() {
	errorBox.textContent = "";
	errorBox.hidden = true;
}

function selectedAlgorithms() {
	const selected = [];
	if (document.getElementById("algo-iterative").checked) {
		selected.push("iterative");
	}
	if (document.getElementById("algo-recursive").checked) {
		selected.push("recursive");
	}
	return selected;
}

function formatMs(value) {
	if (typeof value !== "number" || Number.isNaN(value)) {
		return "-";
	}
	return value.toFixed(4);
}

function renderTable(results) {
	tableBody.innerHTML = "";
	for (const result of results) {
		const row = document.createElement("tr");
		const cells = [
			LABELS[result.algorithm] || result.algorithm,
			SCENARIO_LABELS[result.scenario] || result.scenario || "-",
			String(result.n),
			formatMs(result.time_ms),
		];
		for (const text of cells) {
			const cell = document.createElement("td");
			cell.textContent = text;
			row.appendChild(cell);
		}
		const statusCell = document.createElement("td");
		statusCell.textContent = result.status;
		if (result.status !== "OK") {
			statusCell.className = "status-failed";
		}
		row.appendChild(statusCell);
		tableBody.appendChild(row);
	}
}

function niceMax(value) {
	if (!Number.isFinite(value) || value <= 0) {
		return 1;
	}
	const exponent = Math.floor(Math.log10(value));
	const fraction = value / 10 ** exponent;
	let niceFraction = 10;
	if (fraction <= 1) niceFraction = 1;
	else if (fraction <= 2) niceFraction = 2;
	else if (fraction <= 5) niceFraction = 5;
	return niceFraction * 10 ** exponent;
}

function svgEl(name, attributes) {
	const el = document.createElementNS("http://www.w3.org/2000/svg", name);
	for (const [key, value] of Object.entries(attributes)) {
		el.setAttribute(key, String(value));
	}
	return el;
}

function previewRow(item) {
	const row = document.createElement("tr");
	const rowIdCell = document.createElement("td");
	rowIdCell.textContent = String(item.row_id);
	const amountCell = document.createElement("td");
	amountCell.textContent =
		typeof item.amount === "number" && !Number.isNaN(item.amount)
			? item.amount.toFixed(2)
			: "-";
	row.appendChild(rowIdCell);
	row.appendChild(amountCell);
	return row;
}

function visiblePreviewItems(items, full) {
	if (full || items.length <= 10) {
		return items;
	}
	return [...items.slice(0, 5), ...items.slice(-5)];
}

function renderPreviewTables() {
	if (!lastPreview) {
		return;
	}
	previewBeforeBody.innerHTML = "";
	previewAfterBody.innerHTML = "";
	const full = previewFullInput.checked;
	for (const item of visiblePreviewItems(lastPreview.before || [], full)) {
		previewBeforeBody.appendChild(previewRow(item));
	}
	for (const item of visiblePreviewItems(lastPreview.after || [], full)) {
		previewAfterBody.appendChild(previewRow(item));
	}
}

function renderPreview(preview) {
	if (!preview) {
		return;
	}
	lastPreview = preview;
	renderPreviewTables();
}

function renderSearchResults(payload) {
	const rows = Array.isArray(payload?.results) ? payload.results : [];
	searchTableBody.innerHTML = "";
	if (rows.length === 0) {
		const row = document.createElement("tr");
		const cell = document.createElement("td");
		cell.colSpan = 2;
		cell.className = "empty";
		cell.textContent = "Tidak ada data.";
		row.appendChild(cell);
		searchTableBody.appendChild(row);
	} else {
		for (const item of rows) {
			searchTableBody.appendChild(previewRow(item));
		}
	}
	searchWrap.hidden = false;
	const total = Number.isInteger(payload?.total) ? payload.total : rows.length;
	if (total > rows.length) {
		searchMeta.hidden = false;
		searchMeta.textContent = `Menampilkan ${rows.length} dari ${total} baris.`;
	} else {
		searchMeta.hidden = true;
		searchMeta.textContent = "";
	}
}

async function runSearch() {
	searchError.hidden = true;
	searchError.textContent = "";
	const query = amountQuery.value.trim();
	if (!query) {
		searchError.hidden = false;
		searchError.textContent = "Nominal wajib diisi.";
		return;
	}
	searchButton.disabled = true;
	try {
		const response = await fetch("/api/search", {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ query }),
		});
		let payload = null;
		const contentType = response.headers.get("content-type") || "";
		if (contentType.includes("application/json")) {
			try {
				payload = await response.json();
			} catch {
				payload = null;
			}
		}
		if (!response.ok) {
			searchError.hidden = false;
			searchError.textContent =
				payload?.error || `Pencarian gagal (HTTP ${response.status}).`;
			return;
		}
		renderSearchResults(payload);
	} catch {
		searchError.hidden = false;
		searchError.textContent = "Tidak dapat terhubung ke server.";
	} finally {
		searchButton.disabled = false;
	}
}

previewFullInput.addEventListener("change", renderPreviewTables);
searchButton.addEventListener("click", runSearch);
amountQuery.addEventListener("keydown", (event) => {
	if (event.key === "Enter") {
		event.preventDefault();
		runSearch();
	}
});

function renderChart() {
	chart.innerHTML = "";
	const width = 720;
	const height = 340;
	const margin = { top: 24, right: 24, bottom: 54, left: 68 };
	const plotW = width - margin.left - margin.right;
	const plotH = height - margin.top - margin.bottom;

	const active = Object.keys(COLORS).filter(
		(algorithm) =>
			selectedAlgorithms().includes(algorithm) && history[algorithm].size > 0,
	);
	if (active.length === 0) {
		chart.appendChild(
			svgEl("text", {
				x: width / 2,
				y: height / 2,
				class: "chart-empty",
			}),
		).textContent = "Belum ada data untuk digrafikkan.";
		return;
	}

	const allPoints = active.flatMap((algorithm) =>
		Array.from(history[algorithm].entries()).map(([n, time]) => ({
			n,
			time,
		})),
	);
	const maxN = Math.max(...allPoints.map((p) => p.n), 1);
	const maxTime = niceMax(Math.max(...allPoints.map((p) => p.time), 0.0001));

	const x = (n) => margin.left + (n / maxN) * plotW;
	const y = (time) => margin.top + plotH - (time / maxTime) * plotH;

	const gridCount = 4;
	for (let i = 0; i <= gridCount; i += 1) {
		const ratio = i / gridCount;
		const py = margin.top + plotH - ratio * plotH;
		chart.appendChild(
			svgEl("line", {
				x1: margin.left,
				y1: py,
				x2: margin.left + plotW,
				y2: py,
				class: "chart-grid",
			}),
		);
		const label = svgEl("text", {
			x: margin.left - 10,
			y: py + 4,
			"text-anchor": "end",
			class: "chart-label",
		});
		label.textContent = (maxTime * ratio).toFixed(
			maxTime / gridCount < 0.01 ? 4 : 2,
		);
		chart.appendChild(label);
	}

	const xTickCount = Math.min(gridCount, Math.max(1, maxN));
	for (let i = 0; i <= xTickCount; i += 1) {
		const value = Math.round((maxN * i) / xTickCount);
		const px = margin.left + (value / maxN) * plotW;
		chart.appendChild(
			svgEl("line", {
				x1: px,
				y1: margin.top,
				x2: px,
				y2: margin.top + plotH,
				class: "chart-grid",
			}),
		);
		const label = svgEl("text", {
			x: px,
			y: margin.top + plotH + 20,
			"text-anchor": "middle",
			class: "chart-label",
		});
		label.textContent = String(value);
		chart.appendChild(label);
	}

	chart.appendChild(
		svgEl("line", {
			x1: margin.left,
			y1: margin.top,
			x2: margin.left,
			y2: margin.top + plotH,
			class: "chart-axis",
		}),
	);
	chart.appendChild(
		svgEl("line", {
			x1: margin.left,
			y1: margin.top + plotH,
			x2: margin.left + plotW,
			y2: margin.top + plotH,
			class: "chart-axis",
		}),
	);

	const xTitle = svgEl("text", {
		x: margin.left + plotW / 2,
		y: height - 12,
		"text-anchor": "middle",
		class: "chart-title",
	});
	xTitle.textContent = "Ukuran Input (n)";
	chart.appendChild(xTitle);

	const yTitle = svgEl("text", {
		x: 18,
		y: margin.top + plotH / 2,
		"text-anchor": "middle",
		transform: `rotate(-90 18 ${margin.top + plotH / 2})`,
		class: "chart-title",
	});
	yTitle.textContent = "Waktu (ms)";
	chart.appendChild(yTitle);

	for (const algorithm of active) {
		const points = Array.from(history[algorithm].entries())
			.map(([n, time]) => ({ n, time }))
			.sort((a, b) => a.n - b.n);
		const color = COLORS[algorithm];
		const polyline = svgEl("polyline", {
			fill: "none",
			stroke: color,
			"stroke-width": 2.5,
			"stroke-linejoin": "round",
			"stroke-linecap": "round",
			points: points.map((p) => `${x(p.n)},${y(p.time)}`).join(" "),
		});
		chart.appendChild(polyline);

		for (const point of points) {
			const circle = svgEl("circle", {
				cx: x(point.n),
				cy: y(point.time),
				r: 4.5,
				fill: color,
				stroke: "#fffdf8",
				"stroke-width": 1.5,
			});
			const title = svgEl("title", {});
			title.textContent = `${LABELS[algorithm]} n=${point.n}: ${formatMs(
				point.time,
			)} ms`;
			circle.appendChild(title);
			chart.appendChild(circle);
		}
	}
}

function parseRange(rawValue, reportErrors = true) {
	const match = /^(\d+)\s*-\s*(\d+)(?:\s*:\s*(\d+))?$/.exec(rawValue.trim());
	if (!match) {
		if (reportErrors) {
			showError(
				"Format ukuran input harus awal-akhir atau satu bilangan bulat.",
			);
		}
		return null;
	}
	const start = Number(match[1]);
	const end = Number(match[2]);
	const step = match[3] === undefined ? null : Number(match[3]);
	if (
		!Number.isInteger(start) ||
		!Number.isInteger(end) ||
		start < 1 ||
		end < 1
	) {
		if (reportErrors) {
			showError("Ukuran input n harus berupa bilangan bulat minimal 1.");
		}
		return null;
	}
	if (start > end) {
		if (reportErrors) {
			showError("Batas awal tidak boleh lebih besar dari batas akhir.");
		}
		return null;
	}
	if (end > maxSize) {
		if (reportErrors) {
			showError(
				`Ukuran input n terlalu besar; maksimal ${maxSize.toLocaleString("id-ID")}.`,
			);
		}
		return null;
	}
	if (step !== null && (!Number.isInteger(step) || step < 1)) {
		if (reportErrors) {
			showError("Interval harus berupa bilangan bulat minimal 1.");
		}
		return null;
	}
	return { start, end, step };
}

function buildAutoSizes(start, end) {
	const count = end - start + 1;
	if (count <= 20) {
		return Array.from({ length: count }, (_, index) => start + index);
	}
	const values = new Set([start, end]);
	for (let index = 1; index < 10; index += 1) {
		values.add(Math.round(start * (end / start) ** (index / 10)));
	}
	for (let index = 1; index < 10; index += 1) {
		values.add(Math.round(start + ((end - start) * index) / 10));
	}
	return [...values]
		.filter((value) => value >= start && value <= end)
		.sort((a, b) => a - b);
}

function buildRangeSizes(range) {
	if (range.step !== null) {
		const sizes = [];
		for (let n = range.start; n <= range.end; n += range.step) {
			sizes.push(n);
			if (sizes.length > maxSizes) {
				break;
			}
		}
		if (sizes[sizes.length - 1] !== range.end) {
			sizes.push(range.end);
		}
		if (sizes.length > maxSizes) {
			showError(`Jumlah ukuran input terlalu banyak; maksimal ${maxSizes}.`);
			return null;
		}
		return sizes;
	}
	return buildAutoSizes(range.start, range.end);
}

function parseSizes(rawValue) {
	const value = rawValue.trim();
	if (!value) {
		showError("Ukuran input n wajib diisi.");
		return null;
	}
	const range = parseRange(value, false);
	if (range) {
		return buildRangeSizes(range);
	}
	if (/^\d+\s*-\s*\d+(?:\s*:\s*\d+)?$/.test(value)) {
		parseRange(value, true);
		return null;
	}
	if (!/^\d+$/.test(value)) {
		showError(
			"Format ukuran input harus awal-akhir, awal-akhir:interval, atau satu bilangan bulat.",
		);
		return null;
	}
	const n = Number(value);
	if (!Number.isInteger(n) || n < 1) {
		showError("Ukuran input n harus berupa bilangan bulat minimal 1.");
		return null;
	}
	if (n > maxSize) {
		showError(
			`Ukuran input n terlalu besar; maksimal ${maxSize.toLocaleString("id-ID")}.`,
		);
		return null;
	}
	return [n];
}

function setFormBusy(busy) {
	runButton.disabled = busy;
	scenarioInput.disabled = busy;
	sizeInput.disabled = busy;
	for (const input of algorithmInputs) {
		input.disabled = busy;
	}
	document.querySelectorAll(".preset").forEach((button) => {
		const range = parseRange(button.dataset.range || "", false);
		button.disabled = busy || !range;
	});
}

document.querySelectorAll(".preset").forEach((button) => {
	const range = parseRange(button.dataset.range || "", false);
	button.disabled = !range;
	button.addEventListener("click", () => {
		sizeInput.value = button.dataset.range || "";
		clearError();
	});
});

for (const input of algorithmInputs) {
	input.addEventListener("change", () => {
		clearError();
		renderChart();
	});
}

scenarioInput.addEventListener("change", clearError);

form.addEventListener("submit", async (event) => {
	event.preventDefault();
	clearError();

	const algorithms = selectedAlgorithms();
	if (algorithms.length === 0) {
		showError("Pilih minimal satu algoritma.");
		return;
	}

	const sizes = parseSizes(sizeInput.value);
	if (!sizes) {
		return;
	}

	setFormBusy(true);
	runButton.textContent = "Menghitung...";

	try {
		const response = await fetch("/api/benchmark", {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({
				sizes,
				algorithms,
				scenario: scenarioInput.value,
			}),
		});
		let payload = null;
		const contentType = response.headers.get("content-type") || "";
		if (contentType.includes("application/json")) {
			try {
				payload = await response.json();
			} catch {
				payload = null;
			}
		}
		if (!response.ok) {
			showError(
				payload?.error ||
					`Permintaan benchmark gagal (HTTP ${response.status}).`,
			);
			return;
		}
		if (!payload || !Array.isArray(payload.results)) {
			showError("Respons server tidak valid (bukan JSON benchmark).");
			return;
		}

		renderTable(payload.results);
		renderPreview(payload.preview);
		const runs = Number.isInteger(payload.runs) ? payload.runs : 3;
		const resultSizes = Array.isArray(payload.sizes)
			? payload.sizes
			: [payload.n];
		resultMeta.textContent =
			resultSizes.length > 1
				? `${resultSizes[0]}-${resultSizes[resultSizes.length - 1]}, median ${runs} run.`
				: `n=${resultSizes[0]}, median ${runs} run.`;

		for (const result of payload.results) {
			if (result.status === "OK") {
				history[result.algorithm].set(result.n, result.time_ms);
			} else {
				history[result.algorithm].delete(result.n);
			}
		}
		renderChart();
	} catch {
		showError("Tidak dapat terhubung ke server benchmark.");
	} finally {
		setFormBusy(false);
		runButton.textContent = "Jalankan Benchmark";
	}
});

renderChart();
