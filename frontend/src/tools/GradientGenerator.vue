<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🌈 CSS Gradient Generator</h1>
			<p>Create beautiful CSS gradients visually</p>
		</header>

		<div class="tool-content">
			<div class="gradient-preview" :style="{ background: gradientCSS }"></div>

			<div class="controls-section">
				<div class="control-row">
					<div class="control-group">
						<label>Gradient Type</label>
						<div class="btn-group">
							<button
								@click="type = 'linear'"
								:class="{ active: type === 'linear' }"
							>
								Linear
							</button>
							<button
								@click="type = 'radial'"
								:class="{ active: type === 'radial' }"
							>
								Radial
							</button>
							<button
								@click="type = 'conic'"
								:class="{ active: type === 'conic' }"
							>
								Conic
							</button>
						</div>
					</div>

					<div class="control-group" v-if="type === 'linear'">
						<label>Angle: {{ angle }}°</label>
						<input type="range" v-model.number="angle" min="0" max="360" />
					</div>

					<div class="control-group" v-if="type === 'radial'">
						<label>Shape</label>
						<div class="btn-group">
							<button
								@click="radialShape = 'circle'"
								:class="{ active: radialShape === 'circle' }"
							>
								Circle
							</button>
							<button
								@click="radialShape = 'ellipse'"
								:class="{ active: radialShape === 'ellipse' }"
							>
								Ellipse
							</button>
						</div>
					</div>
				</div>

				<div class="color-stops-section">
					<div class="section-header">
						<h3>Color Stops</h3>
						<button @click="addColorStop" class="btn btn-sm">+ Add Stop</button>
					</div>

					<div class="color-stops">
						<div
							v-for="(stop, index) in colorStops"
							:key="index"
							class="color-stop"
						>
							<input type="color" v-model="stop.color" class="color-input" />
							<input
								type="number"
								v-model.number="stop.position"
								min="0"
								max="100"
								class="position-input"
							/>
							<span class="percent">%</span>
							<button
								@click="removeColorStop(index)"
								class="btn-remove"
								:disabled="colorStops.length <= 2"
							>
								×
							</button>
						</div>
					</div>
				</div>

				<div class="presets-section">
					<h3>🎨 Presets</h3>
					<div class="presets-grid">
						<button
							v-for="(preset, index) in presets"
							:key="index"
							class="preset-btn"
							:style="{ background: preset.css }"
							@click="applyPreset(preset)"
							:title="preset.name"
						></button>
					</div>
				</div>
			</div>

			<div class="output-section">
				<div class="output-header">
					<h3>💻 CSS Code</h3>
					<button @click="copyCSS" class="btn">
						{{ copied ? '✓ Copied' : '📋 Copy CSS' }}
					</button>
				</div>

				<div class="code-block">
					<code>background: {{ gradientCSS }};</code>
				</div>
			</div>

			<div v-if="copied" class="message success">✓ CSS copied to clipboard</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All gradients are generated in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const type = ref('linear')
const angle = ref(90)
const radialShape = ref('circle')
const copied = ref(false)

const colorStops = ref([
	{ color: '#667EEA', position: 0 },
	{ color: '#764BA2', position: 100 },
])

const presets = [
	{
		name: 'Sunset',
		css: 'linear-gradient(90deg, #f093fb 0%, #f5576c 100%)',
		stops: [
			{ color: '#f093fb', position: 0 },
			{ color: '#f5576c', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Ocean',
		css: 'linear-gradient(90deg, #4facfe 0%, #00f2fe 100%)',
		stops: [
			{ color: '#4facfe', position: 0 },
			{ color: '#00f2fe', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Purple',
		css: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
		stops: [
			{ color: '#667eea', position: 0 },
			{ color: '#764ba2', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Fire',
		css: 'linear-gradient(90deg, #f12711 0%, #f5af19 100%)',
		stops: [
			{ color: '#f12711', position: 0 },
			{ color: '#f5af19', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Mint',
		css: 'linear-gradient(90deg, #11998e 0%, #38ef7d 100%)',
		stops: [
			{ color: '#11998e', position: 0 },
			{ color: '#38ef7d', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Night',
		css: 'linear-gradient(90deg, #0f0c29 0%, #302b63 50%, #24243e 100%)',
		stops: [
			{ color: '#0f0c29', position: 0 },
			{ color: '#302b63', position: 50 },
			{ color: '#24243e', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Peach',
		css: 'linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%)',
		stops: [
			{ color: '#ffecd2', position: 0 },
			{ color: '#fcb69f', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
	{
		name: 'Rainbow',
		css: 'linear-gradient(90deg, #f79533 0%, #f37055 15%, #ef4e7b 30%, #a166ab 45%, #5073b8 60%, #1098ad 75%, #07b39b 90%, #6fba82 100%)',
		stops: [
			{ color: '#f79533', position: 0 },
			{ color: '#f37055', position: 15 },
			{ color: '#ef4e7b', position: 30 },
			{ color: '#a166ab', position: 45 },
			{ color: '#5073b8', position: 60 },
			{ color: '#1098ad', position: 75 },
			{ color: '#07b39b', position: 90 },
			{ color: '#6fba82', position: 100 },
		],
		type: 'linear',
		angle: 90,
	},
]

const gradientCSS = computed(() => {
	const stops = colorStops.value
		.sort((a, b) => a.position - b.position)
		.map(s => `${s.color} ${s.position}%`)
		.join(', ')

	if (type.value === 'linear') {
		return `linear-gradient(${angle.value}deg, ${stops})`
	} else if (type.value === 'radial') {
		return `radial-gradient(${radialShape.value}, ${stops})`
	} else {
		return `conic-gradient(from ${angle.value}deg, ${stops})`
	}
})

function addColorStop() {
	const lastPosition = colorStops.value[colorStops.value.length - 1].position
	const newPosition = Math.min(100, lastPosition + 10)
	colorStops.value.push({ color: '#ffffff', position: newPosition })
}

function removeColorStop(index) {
	if (colorStops.value.length > 2) {
		colorStops.value.splice(index, 1)
	}
}

function applyPreset(preset) {
	colorStops.value = JSON.parse(JSON.stringify(preset.stops))
	type.value = preset.type
	angle.value = preset.angle
}

async function copyCSS() {
	try {
		await navigator.clipboard.writeText(`background: ${gradientCSS.value};`)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}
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

.gradient-preview {
	width: 100%;
	height: 200px;
	border-radius: var(--radius-lg);
	box-shadow: var(--shadow-md);
	margin-bottom: 2rem;
}

.controls-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.control-row {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1.5rem;
	margin-bottom: 1.5rem;
}

.control-group {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input[type='range'] {
		width: 100%;
		height: 6px;
		border-radius: 3px;
		background: var(--bg-tertiary);

		&::-webkit-slider-thumb {
			appearance: none;
			width: 18px;
			height: 18px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}
}

.btn-group {
	display: flex;
	gap: 0;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	padding: 0.25rem;

	button {
		flex: 1;
		padding: 0.5rem 1rem;
		font-size: 0.875rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);

		&.active {
			background: var(--bg-secondary);
			color: var(--accent);
			box-shadow: var(--shadow-sm);
		}

		&:hover:not(.active) {
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
	}
}

.color-stops-section {
	margin-bottom: 1.5rem;
}

.section-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;

	h3 {
		font-size: 1rem;
		margin: 0;
	}
}

.btn-sm {
	padding: 0.375rem 0.75rem;
	font-size: 0.8125rem;
	color: var(--on-accent);
}

.color-stops {
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
}

.color-stop {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	padding: 0.75rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
}

.color-input {
	width: 50px;
	height: 36px;
	padding: 2px;
	border: 2px solid var(--border);
	border-radius: var(--radius-sm);
	cursor: pointer;

	&::-webkit-color-swatch-wrapper {
		padding: 2px;
	}

	&::-webkit-color-swatch {
		border-radius: 2px;
		border: none;
	}
}

.position-input {
	width: 70px;
	text-align: center;
}

.percent {
	font-size: 0.875rem;
	color: var(--text-tertiary);
}

.btn-remove {
	width: 32px;
	height: 32px;
	padding: 0;
	font-size: 1.25rem;
	background: transparent;
	color: var(--text-tertiary);
	border: 1px solid var(--border);

	&:hover:not(:disabled) {
		color: var(--error);
		border-color: var(--error);
		background: transparent;
		transform: none;
		box-shadow: none;
	}

	&:disabled {
		opacity: 0.3;
	}
}

.presets-section {
	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.presets-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(60px, 1fr));
	gap: 0.75rem;
}

.preset-btn {
	height: 50px;
	border: 2px solid transparent;
	border-radius: var(--radius-md);
	cursor: pointer;
	transition: all $transition-fast;

	&:hover {
		transform: scale(1.05);
		border-color: var(--accent);
		box-shadow: var(--shadow-md);
	}
}

.output-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
}

.output-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;

	h3 {
		font-size: 1rem;
		margin: 0;
	}
}

.code-block {
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	overflow-x: auto;

	code {
		font-size: 0.875rem;
		line-height: 1.6;
		word-break: break-all;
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
