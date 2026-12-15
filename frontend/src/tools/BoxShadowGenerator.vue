<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🎭 Box Shadow Generator</h1>
			<p>Create and customize CSS box shadows visually</p>
		</header>

		<div class="tool-content">
			<div class="preview-section">
				<div class="preview-box" :style="{ boxShadow: boxShadowCSS }">
					Preview
				</div>
			</div>

			<div class="controls-section">
				<h3>⚙️ Shadow Settings</h3>

				<div class="shadows-list">
					<div
						v-for="(shadow, index) in shadows"
						:key="index"
						class="shadow-controls"
					>
						<div class="shadow-header">
							<span class="shadow-title">Shadow {{ index + 1 }}</span>
							<button
								@click="removeShadow(index)"
								class="btn-remove"
								:disabled="shadows.length <= 1"
							>
								×
							</button>
						</div>

						<div class="control-grid">
							<div class="control-item">
								<label>Horizontal: {{ shadow.x }}px</label>
								<input
									type="range"
									v-model.number="shadow.x"
									min="-100"
									max="100"
								/>
							</div>

							<div class="control-item">
								<label>Vertical: {{ shadow.y }}px</label>
								<input
									type="range"
									v-model.number="shadow.y"
									min="-100"
									max="100"
								/>
							</div>

							<div class="control-item">
								<label>Blur: {{ shadow.blur }}px</label>
								<input
									type="range"
									v-model.number="shadow.blur"
									min="0"
									max="100"
								/>
							</div>

							<div class="control-item">
								<label>Spread: {{ shadow.spread }}px</label>
								<input
									type="range"
									v-model.number="shadow.spread"
									min="-50"
									max="50"
								/>
							</div>

							<div class="control-item color-control">
								<label>Color</label>
								<div class="color-row">
									<input
										type="color"
										v-model="shadow.color"
										class="color-picker"
									/>
									<input
										type="text"
										v-model="shadow.color"
										class="color-text"
									/>
								</div>
							</div>

							<div class="control-item">
								<label>Opacity: {{ Math.round(shadow.opacity * 100) }}%</label>
								<input
									type="range"
									v-model.number="shadow.opacity"
									min="0"
									max="1"
									step="0.01"
								/>
							</div>

							<div class="control-item checkbox">
								<label>
									<input type="checkbox" v-model="shadow.inset" />
									Inset Shadow
								</label>
							</div>
						</div>
					</div>
				</div>

				<button @click="addShadow" class="btn btn-add">
					+ Add Shadow Layer
				</button>
			</div>

			<div class="presets-section">
				<h3>🎨 Presets</h3>
				<div class="presets-grid">
					<button
						v-for="(preset, index) in presets"
						:key="index"
						class="preset-btn"
						@click="applyPreset(preset)"
					>
						<div
							class="preset-preview"
							:style="{ boxShadow: preset.css }"
						></div>
						<span class="preset-name">{{ preset.name }}</span>
					</button>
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
					<code>box-shadow: {{ boxShadowCSS }};</code>
				</div>
			</div>

			<div v-if="copied" class="message success">✓ CSS copied to clipboard</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All shadow generation happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const copied = ref(false)

const shadows = ref([
	{
		x: 0,
		y: 4,
		blur: 6,
		spread: -1,
		color: '#000000',
		opacity: 0.1,
		inset: false,
	},
	{
		x: 0,
		y: 2,
		blur: 4,
		spread: -2,
		color: '#000000',
		opacity: 0.1,
		inset: false,
	},
])

const presets = [
	{
		name: 'Subtle',
		css: '0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24)',
		shadows: [
			{
				x: 0,
				y: 1,
				blur: 3,
				spread: 0,
				color: '#000000',
				opacity: 0.12,
				inset: false,
			},
			{
				x: 0,
				y: 1,
				blur: 2,
				spread: 0,
				color: '#000000',
				opacity: 0.24,
				inset: false,
			},
		],
	},
	{
		name: 'Medium',
		css: '0 4px 6px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.1)',
		shadows: [
			{
				x: 0,
				y: 4,
				blur: 6,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
			{
				x: 0,
				y: 2,
				blur: 4,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
		],
	},
	{
		name: 'Large',
		css: '0 10px 25px rgba(0,0,0,0.15), 0 6px 10px rgba(0,0,0,0.1)',
		shadows: [
			{
				x: 0,
				y: 10,
				blur: 25,
				spread: 0,
				color: '#000000',
				opacity: 0.15,
				inset: false,
			},
			{
				x: 0,
				y: 6,
				blur: 10,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
		],
	},
	{
		name: 'Sharp',
		css: '0 1px 1px rgba(0,0,0,0.25)',
		shadows: [
			{
				x: 0,
				y: 1,
				blur: 1,
				spread: 0,
				color: '#000000',
				opacity: 0.25,
				inset: false,
			},
		],
	},
	{
		name: 'Dreamy',
		css: '0 25px 50px -12px rgba(0,0,0,0.25)',
		shadows: [
			{
				x: 0,
				y: 25,
				blur: 50,
				spread: -12,
				color: '#000000',
				opacity: 0.25,
				inset: false,
			},
		],
	},
	{
		name: 'Inset',
		css: 'inset 0 2px 4px rgba(0,0,0,0.1)',
		shadows: [
			{
				x: 0,
				y: 2,
				blur: 4,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: true,
			},
		],
	},
	{
		name: 'Colored',
		css: '0 4px 14px rgba(59, 130, 246, 0.4)',
		shadows: [
			{
				x: 0,
				y: 4,
				blur: 14,
				spread: 0,
				color: '#3B82F6',
				opacity: 0.4,
				inset: false,
			},
		],
	},
	{
		name: 'Layered',
		css: '0 0 0 1px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.1), 0 4px 8px rgba(0,0,0,0.1)',
		shadows: [
			{
				x: 0,
				y: 0,
				blur: 0,
				spread: 1,
				color: '#000000',
				opacity: 0.05,
				inset: false,
			},
			{
				x: 0,
				y: 1,
				blur: 2,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
			{
				x: 0,
				y: 2,
				blur: 4,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
			{
				x: 0,
				y: 4,
				blur: 8,
				spread: 0,
				color: '#000000',
				opacity: 0.1,
				inset: false,
			},
		],
	},
]

const boxShadowCSS = computed(() => {
	return shadows.value
		.map(s => {
			const inset = s.inset ? 'inset ' : ''
			const rgba = hexToRgba(s.color, s.opacity)
			return `${inset}${s.x}px ${s.y}px ${s.blur}px ${s.spread}px ${rgba}`
		})
		.join(', ')
})

function hexToRgba(hex, opacity) {
	const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
	if (result) {
		const r = parseInt(result[1], 16)
		const g = parseInt(result[2], 16)
		const b = parseInt(result[3], 16)
		return `rgba(${r}, ${g}, ${b}, ${opacity})`
	}
	return `rgba(0, 0, 0, ${opacity})`
}

function addShadow() {
	shadows.value.push({
		x: 0,
		y: 4,
		blur: 6,
		spread: 0,
		color: '#000000',
		opacity: 0.1,
		inset: false,
	})
}

function removeShadow(index) {
	if (shadows.value.length > 1) {
		shadows.value.splice(index, 1)
	}
}

function applyPreset(preset) {
	shadows.value = JSON.parse(JSON.stringify(preset.shadows))
}

async function copyCSS() {
	try {
		await navigator.clipboard.writeText(`box-shadow: ${boxShadowCSS.value};`)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch (err) {
		console.error('Failed to copy:', err)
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

.preview-section {
	display: flex;
	justify-content: center;
	padding: 4rem 2rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.preview-box {
	width: 200px;
	height: 150px;
	display: flex;
	align-items: center;
	justify-content: center;
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	font-weight: 600;
	color: var(--text-primary);
	transition: box-shadow $transition-base;
}

.controls-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.shadows-list {
	display: flex;
	flex-direction: column;
	gap: 1.5rem;
	margin-bottom: 1.5rem;
}

.shadow-controls {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
}

.shadow-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
}

.shadow-title {
	font-weight: 600;
	font-size: 0.875rem;
}

.btn-remove {
	width: 28px;
	height: 28px;
	padding: 0;
	font-size: 1.125rem;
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

.control-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
	gap: 1rem;
}

.control-item {
	label {
		display: block;
		font-size: 0.8125rem;
		font-weight: 500;
		color: var(--text-secondary);
		margin-bottom: 0.375rem;
	}

	input[type='range'] {
		width: 100%;
		height: 6px;
		border-radius: 3px;
		background: var(--bg-secondary);

		&::-webkit-slider-thumb {
			appearance: none;
			width: 16px;
			height: 16px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}

	&.checkbox {
		display: flex;
		align-items: center;

		label {
			display: flex;
			align-items: center;
			gap: 0.5rem;
			margin: 0;
			cursor: pointer;

			input[type='checkbox'] {
				width: auto;
			}
		}
	}
}

.color-control {
	.color-row {
		display: flex;
		gap: 0.5rem;
	}

	.color-picker {
		width: 44px;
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

	.color-text {
		flex: 1;
		font-size: 0.875rem;
	}
}

.btn-add {
	width: 100%;
}

.presets-section {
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

.presets-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
	gap: 1rem;
}

.preset-btn {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 0.5rem;
	padding: 1rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	cursor: pointer;
	transition: all $transition-fast;

	&:hover {
		border-color: var(--accent);
		transform: translateY(-2px);
		box-shadow: var(--shadow-md);
	}
}

.preset-preview {
	width: 60px;
	height: 40px;
	background: var(--bg-secondary);
	border-radius: var(--radius-sm);
}

.preset-name {
	font-size: 0.75rem;
	font-weight: 500;
	color: var(--text-secondary);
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
