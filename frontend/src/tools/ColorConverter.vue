<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🎨 Color Converter</h1>
			<p>Convert colors between HEX, RGB, HSL, and HSV formats</p>
		</header>

		<div class="tool-content">
			<div class="color-preview-section">
				<div class="color-preview" :style="{ background: currentColor }"></div>
				<div class="color-name" v-if="colorName">{{ colorName }}</div>
			</div>

			<div class="color-inputs">
				<!-- HEX -->
				<div class="input-card">
					<div class="input-header">
						<span class="format-label">HEX</span>
						<button @click="copyValue(hex)" class="btn-copy">
							{{ copiedValue === hex ? '✓' : '📋' }}
						</button>
					</div>
					<div class="input-row">
						<span class="hash">#</span>
						<input
							type="text"
							v-model="hexInput"
							@input="updateFromHex"
							maxlength="6"
							placeholder="000000"
							class="hex-input"
						/>
					</div>
				</div>

				<!-- RGB -->
				<div class="input-card">
					<div class="input-header">
						<span class="format-label">RGB</span>
						<button @click="copyValue(rgbString)" class="btn-copy">
							{{ copiedValue === rgbString ? '✓' : '📋' }}
						</button>
					</div>
					<div class="input-row triple">
						<div class="input-group">
							<label>R</label>
							<input
								type="number"
								v-model.number="rgb.r"
								@input="updateFromRgb"
								min="0"
								max="255"
							/>
						</div>
						<div class="input-group">
							<label>G</label>
							<input
								type="number"
								v-model.number="rgb.g"
								@input="updateFromRgb"
								min="0"
								max="255"
							/>
						</div>
						<div class="input-group">
							<label>B</label>
							<input
								type="number"
								v-model.number="rgb.b"
								@input="updateFromRgb"
								min="0"
								max="255"
							/>
						</div>
					</div>
				</div>

				<!-- HSL -->
				<div class="input-card">
					<div class="input-header">
						<span class="format-label">HSL</span>
						<button @click="copyValue(hslString)" class="btn-copy">
							{{ copiedValue === hslString ? '✓' : '📋' }}
						</button>
					</div>
					<div class="input-row triple">
						<div class="input-group">
							<label>H</label>
							<input
								type="number"
								v-model.number="hsl.h"
								@input="updateFromHsl"
								min="0"
								max="360"
							/>
						</div>
						<div class="input-group">
							<label>S</label>
							<input
								type="number"
								v-model.number="hsl.s"
								@input="updateFromHsl"
								min="0"
								max="100"
							/>
						</div>
						<div class="input-group">
							<label>L</label>
							<input
								type="number"
								v-model.number="hsl.l"
								@input="updateFromHsl"
								min="0"
								max="100"
							/>
						</div>
					</div>
				</div>

				<!-- HSV/HSB -->
				<div class="input-card">
					<div class="input-header">
						<span class="format-label">HSV / HSB</span>
						<button @click="copyValue(hsvString)" class="btn-copy">
							{{ copiedValue === hsvString ? '✓' : '📋' }}
						</button>
					</div>
					<div class="input-row triple">
						<div class="input-group">
							<label>H</label>
							<input
								type="number"
								v-model.number="hsv.h"
								@input="updateFromHsv"
								min="0"
								max="360"
							/>
						</div>
						<div class="input-group">
							<label>S</label>
							<input
								type="number"
								v-model.number="hsv.s"
								@input="updateFromHsv"
								min="0"
								max="100"
							/>
						</div>
						<div class="input-group">
							<label>V</label>
							<input
								type="number"
								v-model.number="hsv.v"
								@input="updateFromHsv"
								min="0"
								max="100"
							/>
						</div>
					</div>
				</div>
			</div>

			<!-- Color Picker -->
			<div class="picker-section">
				<h3>🎯 Color Picker</h3>
				<div class="picker-container">
					<input
						type="color"
						v-model="pickerColor"
						@input="updateFromPicker"
						class="color-picker"
					/>
					<span class="picker-hint">Click to pick a color</span>
				</div>
			</div>

			<!-- CSS Output -->
			<div class="css-output">
				<h3>💻 CSS Values</h3>
				<div class="css-grid">
					<div class="css-item">
						<code>color: {{ hex }};</code>
						<button @click="copyValue(`color: ${hex};`)" class="btn-copy-small">
							📋
						</button>
					</div>
					<div class="css-item">
						<code>color: {{ rgbString }};</code>
						<button
							@click="copyValue(`color: ${rgbString};`)"
							class="btn-copy-small"
						>
							📋
						</button>
					</div>
					<div class="css-item">
						<code>color: {{ hslString }};</code>
						<button
							@click="copyValue(`color: ${hslString};`)"
							class="btn-copy-small"
						>
							📋
						</button>
					</div>
				</div>
			</div>

			<!-- Color Harmonies -->
			<div class="harmonies-section">
				<h3>🎭 Color Harmonies</h3>
				<div class="harmony-row">
					<div class="harmony-label">Complementary</div>
					<div class="harmony-colors">
						<div
							v-for="(color, i) in complementary"
							:key="'comp-' + i"
							class="harmony-swatch"
							:style="{ background: color }"
							@click="setColor(color)"
							:title="color"
						></div>
					</div>
				</div>
				<div class="harmony-row">
					<div class="harmony-label">Triadic</div>
					<div class="harmony-colors">
						<div
							v-for="(color, i) in triadic"
							:key="'tri-' + i"
							class="harmony-swatch"
							:style="{ background: color }"
							@click="setColor(color)"
							:title="color"
						></div>
					</div>
				</div>
				<div class="harmony-row">
					<div class="harmony-label">Analogous</div>
					<div class="harmony-colors">
						<div
							v-for="(color, i) in analogous"
							:key="'ana-' + i"
							class="harmony-swatch"
							:style="{ background: color }"
							@click="setColor(color)"
							:title="color"
						></div>
					</div>
				</div>
			</div>

			<div v-if="copiedValue" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All color conversions happen in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, onMounted, ref } from 'vue'

const hexInput = ref('3B82F6')
const rgb = ref({ r: 59, g: 130, b: 246 })
const hsl = ref({ h: 217, s: 91, l: 60 })
const hsv = ref({ h: 217, s: 76, v: 96 })
const pickerColor = ref('#3B82F6')
const copiedValue = ref(null)

const hex = computed(() => `#${hexInput.value.toUpperCase()}`)
const rgbString = computed(
	() => `rgb(${rgb.value.r}, ${rgb.value.g}, ${rgb.value.b})`,
)
const hslString = computed(
	() => `hsl(${hsl.value.h}, ${hsl.value.s}%, ${hsl.value.l}%)`,
)
const hsvString = computed(
	() => `hsv(${hsv.value.h}, ${hsv.value.s}%, ${hsv.value.v}%)`,
)
const currentColor = computed(() => hex.value)

const colorName = computed(() => {
	const names = {
		'#FF0000': 'Red',
		'#00FF00': 'Lime',
		'#0000FF': 'Blue',
		'#FFFF00': 'Yellow',
		'#FF00FF': 'Magenta',
		'#00FFFF': 'Cyan',
		'#FFFFFF': 'White',
		'#000000': 'Black',
		'#808080': 'Gray',
		'#3B82F6': 'Blue 500',
		'#10B981': 'Emerald 500',
		'#F59E0B': 'Amber 500',
	}
	return names[hex.value.toUpperCase()] || null
})

// Color Harmonies
const complementary = computed(() => {
	const h = hsl.value.h
	return [hex.value, hslToHex((h + 180) % 360, hsl.value.s, hsl.value.l)]
})

const triadic = computed(() => {
	const h = hsl.value.h
	return [
		hex.value,
		hslToHex((h + 120) % 360, hsl.value.s, hsl.value.l),
		hslToHex((h + 240) % 360, hsl.value.s, hsl.value.l),
	]
})

const analogous = computed(() => {
	const h = hsl.value.h
	return [
		hslToHex((h - 30 + 360) % 360, hsl.value.s, hsl.value.l),
		hex.value,
		hslToHex((h + 30) % 360, hsl.value.s, hsl.value.l),
	]
})

// Conversion functions
function hexToRgb(hex) {
	const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
	return result
		? {
				r: parseInt(result[1], 16),
				g: parseInt(result[2], 16),
				b: parseInt(result[3], 16),
			}
		: { r: 0, g: 0, b: 0 }
}

function rgbToHex(r, g, b) {
	return ((1 << 24) + (r << 16) + (g << 8) + b)
		.toString(16)
		.slice(1)
		.toUpperCase()
}

function rgbToHsl(r, g, b) {
	r /= 255
	g /= 255
	b /= 255
	const max = Math.max(r, g, b),
		min = Math.min(r, g, b)
	let h,
		s,
		l = (max + min) / 2

	if (max === min) {
		h = s = 0
	} else {
		const d = max - min
		s = l > 0.5 ? d / (2 - max - min) : d / (max + min)
		switch (max) {
			case r:
				h = ((g - b) / d + (g < b ? 6 : 0)) / 6
				break
			case g:
				h = ((b - r) / d + 2) / 6
				break
			case b:
				h = ((r - g) / d + 4) / 6
				break
		}
	}

	return {
		h: Math.round(h * 360),
		s: Math.round(s * 100),
		l: Math.round(l * 100),
	}
}

function hslToRgb(h, s, l) {
	h /= 360
	s /= 100
	l /= 100
	let r, g, b

	if (s === 0) {
		r = g = b = l
	} else {
		const hue2rgb = (p, q, t) => {
			if (t < 0) t += 1
			if (t > 1) t -= 1
			if (t < 1 / 6) return p + (q - p) * 6 * t
			if (t < 1 / 2) return q
			if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6
			return p
		}

		const q = l < 0.5 ? l * (1 + s) : l + s - l * s
		const p = 2 * l - q
		r = hue2rgb(p, q, h + 1 / 3)
		g = hue2rgb(p, q, h)
		b = hue2rgb(p, q, h - 1 / 3)
	}

	return {
		r: Math.round(r * 255),
		g: Math.round(g * 255),
		b: Math.round(b * 255),
	}
}

function rgbToHsv(r, g, b) {
	r /= 255
	g /= 255
	b /= 255
	const max = Math.max(r, g, b),
		min = Math.min(r, g, b)
	let h,
		s,
		v = max
	const d = max - min
	s = max === 0 ? 0 : d / max

	if (max === min) {
		h = 0
	} else {
		switch (max) {
			case r:
				h = (g - b) / d + (g < b ? 6 : 0)
				break
			case g:
				h = (b - r) / d + 2
				break
			case b:
				h = (r - g) / d + 4
				break
		}
		h /= 6
	}

	return {
		h: Math.round(h * 360),
		s: Math.round(s * 100),
		v: Math.round(v * 100),
	}
}

function hsvToRgb(h, s, v) {
	h /= 360
	s /= 100
	v /= 100
	let r, g, b
	const i = Math.floor(h * 6)
	const f = h * 6 - i
	const p = v * (1 - s)
	const q = v * (1 - f * s)
	const t = v * (1 - (1 - f) * s)

	switch (i % 6) {
		case 0:
			r = v
			g = t
			b = p
			break
		case 1:
			r = q
			g = v
			b = p
			break
		case 2:
			r = p
			g = v
			b = t
			break
		case 3:
			r = p
			g = q
			b = v
			break
		case 4:
			r = t
			g = p
			b = v
			break
		case 5:
			r = v
			g = p
			b = q
			break
	}

	return {
		r: Math.round(r * 255),
		g: Math.round(g * 255),
		b: Math.round(b * 255),
	}
}

function hslToHex(h, s, l) {
	const rgbVal = hslToRgb(h, s, l)
	return '#' + rgbToHex(rgbVal.r, rgbVal.g, rgbVal.b)
}

// Update functions
function updateFromHex() {
	const cleanHex = hexInput.value.replace(/[^a-fA-F0-9]/g, '').slice(0, 6)
	hexInput.value = cleanHex

	if (cleanHex.length === 6) {
		rgb.value = hexToRgb(cleanHex)
		hsl.value = rgbToHsl(rgb.value.r, rgb.value.g, rgb.value.b)
		hsv.value = rgbToHsv(rgb.value.r, rgb.value.g, rgb.value.b)
		pickerColor.value = hex.value
	}
}

function updateFromRgb() {
	rgb.value.r = Math.min(255, Math.max(0, rgb.value.r || 0))
	rgb.value.g = Math.min(255, Math.max(0, rgb.value.g || 0))
	rgb.value.b = Math.min(255, Math.max(0, rgb.value.b || 0))

	hexInput.value = rgbToHex(rgb.value.r, rgb.value.g, rgb.value.b)
	hsl.value = rgbToHsl(rgb.value.r, rgb.value.g, rgb.value.b)
	hsv.value = rgbToHsv(rgb.value.r, rgb.value.g, rgb.value.b)
	pickerColor.value = hex.value
}

function updateFromHsl() {
	hsl.value.h = Math.min(360, Math.max(0, hsl.value.h || 0))
	hsl.value.s = Math.min(100, Math.max(0, hsl.value.s || 0))
	hsl.value.l = Math.min(100, Math.max(0, hsl.value.l || 0))

	rgb.value = hslToRgb(hsl.value.h, hsl.value.s, hsl.value.l)
	hexInput.value = rgbToHex(rgb.value.r, rgb.value.g, rgb.value.b)
	hsv.value = rgbToHsv(rgb.value.r, rgb.value.g, rgb.value.b)
	pickerColor.value = hex.value
}

function updateFromHsv() {
	hsv.value.h = Math.min(360, Math.max(0, hsv.value.h || 0))
	hsv.value.s = Math.min(100, Math.max(0, hsv.value.s || 0))
	hsv.value.v = Math.min(100, Math.max(0, hsv.value.v || 0))

	rgb.value = hsvToRgb(hsv.value.h, hsv.value.s, hsv.value.v)
	hexInput.value = rgbToHex(rgb.value.r, rgb.value.g, rgb.value.b)
	hsl.value = rgbToHsl(rgb.value.r, rgb.value.g, rgb.value.b)
	pickerColor.value = hex.value
}

function updateFromPicker() {
	hexInput.value = pickerColor.value.replace('#', '').toUpperCase()
	updateFromHex()
}

function setColor(color) {
	hexInput.value = color.replace('#', '').toUpperCase()
	updateFromHex()
}

async function copyValue(value) {
	try {
		await navigator.clipboard.writeText(value)
		copiedValue.value = value
		setTimeout(() => (copiedValue.value = null), 2000)
	} catch {
	}
}

onMounted(() => {
	updateFromHex()
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
	margin: 0 auto;
}

.tool-header {
	margin-bottom: 2rem;

	h1 {
		font-size: 1.75rem;
		margin-bottom: 0.375rem;
	}

	p {
		color: var(--text-secondary);
		margin: 0;
	}
}

.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.375rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.color-preview-section {
	text-align: center;
	margin-bottom: 2rem;
}

.color-preview {
	width: 100%;
	height: 120px;
	border-radius: var(--radius-lg);
	box-shadow: var(--shadow-md);
	transition: background $transition-base;
}

.color-name {
	margin-top: 0.75rem;
	font-size: 0.9375rem;
	font-weight: 500;
	color: var(--text-secondary);
}

.color-inputs {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1rem;
	margin-bottom: 2rem;
}

.input-card {
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
}

.input-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.75rem;
}

.format-label {
	font-size: 0.875rem;
	font-weight: 600;
	color: var(--text-primary);
}

.btn-copy {
	padding: 0.25rem 0.5rem;
	font-size: 0.75rem;
	background: transparent;
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-tertiary);
		transform: none;
		box-shadow: none;
	}
}

.input-row {
	display: flex;
	align-items: center;
	gap: 0.5rem;

	&.triple {
		.input-group {
			flex: 1;

			label {
				font-size: 0.75rem;
				font-weight: 500;
				color: var(--text-tertiary);
				margin-bottom: 0.25rem;
			}

			input {
				text-align: center;
				padding: 0.5rem;
			}
		}
	}
}

.hash {
	font-size: 1.125rem;
	font-weight: 600;
	color: var(--text-tertiary);
}

.hex-input {
	flex: 1;
	font-family: 'JetBrains Mono', monospace;
	font-size: 1rem;
	text-transform: uppercase;
}

.picker-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.picker-container {
	display: flex;
	align-items: center;
	gap: 1rem;
}

.color-picker {
	width: 80px;
	height: 50px;
	padding: 0;
	border: 2px solid var(--border);
	border-radius: var(--radius-md);
	cursor: pointer;

	&::-webkit-color-swatch-wrapper {
		padding: 4px;
	}

	&::-webkit-color-swatch {
		border-radius: calc(var(--radius-md) - 4px);
		border: none;
	}
}

.picker-hint {
	font-size: 0.875rem;
	color: var(--text-tertiary);
}

.css-output {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.css-grid {
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
}

.css-item {
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 0.75rem 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	code {
		font-size: 0.875rem;
	}
}

.btn-copy-small {
	padding: 0.25rem 0.5rem;
	font-size: 0.75rem;
	background: transparent;
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-secondary);
		transform: none;
		box-shadow: none;
	}
}

.harmonies-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.harmony-row {
	display: flex;
	align-items: center;
	gap: 1rem;
	margin-bottom: 1rem;

	&:last-child {
		margin-bottom: 0;
	}
}

.harmony-label {
	min-width: 120px;
	font-size: 0.875rem;
	font-weight: 500;
	color: var(--text-secondary);
}

.harmony-colors {
	display: flex;
	gap: 0.5rem;
}

.harmony-swatch {
	width: 40px;
	height: 40px;
	border-radius: var(--radius-sm);
	cursor: pointer;
	box-shadow: var(--shadow-sm);
	transition: transform $transition-fast;

	&:hover {
		transform: scale(1.1);
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	margin-top: 2rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.icon {
		flex-shrink: 0;
	}
}
</style>
