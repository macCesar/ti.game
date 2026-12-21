// The asset builder and the running demo share the same centerlines.
// Consecutive arcs meet tangentially. Gaps between arcs are straightaways.
var line = [], sweeping = [];
function arc(points, cx, cy, radius, from, to) {
	var steps = Math.ceil(Math.abs(to - from) * radius / 24);
	for (var i = 0; i <= steps; i++) {
		var angle = from + (to - from) * i / steps;
		points.push([cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)]);
	}
}

var pi = Math.PI;
var turn = Math.acos(0.28);
arc(line, 1460, 1460, 356, pi / 2, 0);
arc(line, 1566, 1460, 250, 0, -turn);
arc(line, 1706, 980, 250, pi - turn, pi + turn);
arc(line, 1566, 500, 250, turn, 0);
arc(line, 1548, 500, 268, 0, -pi / 2);
arc(line, 500, 458, 226, -pi / 2, -3 * pi / 2);
arc(line, 862, 910, 226, -pi / 2, pi / 2);
arc(line, 558, 1476, 340, -pi / 2, -3 * pi / 2);

// Each checkpoint spans the road perpendicular to the driving direction.
// Rotation is clockwise from up, just like the car.
function gate(x, y, rotation) {
	return { x: x, y: y, rotation: rotation };
}

// Track 3. Two opposite arcs offset the road by 300 px, then the
// mirrored pair returns it to the original heading and alignment.
var bend = Math.acos(0.8);
arc(sweeping, 2700, 2796, 900, pi / 2, 0);
arc(sweeping, 2850, 2796, 750, 0, -bend);
arc(sweeping, 4050, 1896, 750, pi - bend, pi + bend);
arc(sweeping, 2850, 996, 750, bend, 0);
arc(sweeping, 2950, 996, 650, 0, -pi / 2);
arc(sweeping, 1250, 1196, 850, -pi / 2, -pi);
arc(sweeping, 1250, 1196, 850, pi, pi - bend);
arc(sweeping, -110, 2216, 850, -bend, 0);
arc(sweeping, 1640, 2796, 900, pi, pi / 2);

function depth(x, y) {
	var line = this.line;
	var best = Infinity;
	var a = line[line.length - 1];
	for (var i = 0; i < line.length; i++) {
		var b = line[i];
		var dx = b[0] - a[0], dy = b[1] - a[1];
		var px = x - a[0], py = y - a[1];
		var length2 = dx * dx + dy * dy;
		if (length2 > 0.001) {
			var t = Math.max(0, Math.min(1, (px * dx + py * dy) / length2));
			px -= t * dx;
			py -= t * dy;
			best = Math.min(best, px * px + py * py);
		}
		a = b;
	}
	return Math.sqrt(best) - this.halfWidth;
}

module.exports = {
	size: 2048, startX: 680, startY: 1816, finishX: 1024,
	checkpoints: [
		gate(1816, 1460, 0), gate(1456, 980, 0), gate(1816, 500, 0),
		gate(1200, 232, 270), gate(274, 458, 180), gate(666, 684, 90),
		gate(1088, 910, 180), gate(700, 1136, 270), gate(218, 1476, 180)
	],
	line: line, halfWidth: 140, depth: depth,
	gravel: { x: 960, y: 92, width: 448, height: 112 }
};

module.exports.sweeping = {
	size: 4096, startX: 1740, startY: 3696, finishX: 2128,
	checkpoints: [
		gate(3600, 2796, 0), gate(3300, 1896, 0), gate(3600, 996, 0),
		gate(2048, 346, 270), gate(400, 1196, 180), gate(740, 2500, 180)
	],
	line: sweeping, halfWidth: 180, depth: depth,
	gravel: { x: 2160, y: 166, width: 576, height: 144 }
};

module.exports.gate = gate;
