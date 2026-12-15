<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔺 CSS Triangle Generator</h1>
			<p>Create pure CSS triangles without images</p>
		</header>

		<div class="tool-content">
			<div class="generator-grid">
				<div class="controls-panel">
					<h3>Settings</h3>

					<div class="control-group">
						<label>Direction</label>
						<div class="direction-grid">
							<button
								v-for="dir in ['top', 'right', 'bottom', 'left']"
								:key="dir"
								:class="{ active: direction === dir }"
								@click="direction = dir"
							>
								{{ dir.charAt(0).toUpperCase() + dir.slice(1) }}
							</button>
						</div>
					</div>

					<div class="control-group">
						<label>Color</label>
						<div class="color-row">
							<input type="color" v-model="color" />
							<input type="text" v-model="color" />
						</div>
					</div>

					<div class="control-group">
						<label>Width: {{ width }}px</label>
						<input type="range" v-model.number="width" min="0" max="500" />
					</div>

					<div class="control-group">
						<label>Height: {{ height }}px</label>
						<input type="range" v-model.number="height" min="0" max="500" />
					</div>
				</div>

				<div class="preview-panel">
					<div class="canvas" tabindex="0" role="region" aria-label="Triangle preview">
						<div class="triangle" :style="triangleStyle"></div>
					</div>

					<div class="code-box">
						<h4>CSS Code</h4>
						<pre>
width: 0;
height: 0;
border-style: solid;
{{ cssOutput }}</pre
						>
						<button @click="copy" class="btn-copy">Copy CSS</button>
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const direction = ref('top')
const color = ref('#00FF88')
const width = ref(100)
const height = ref(100)

const triangleStyle = computed(() => {
	const w = width.value
	const h = height.value
	const c = color.value
	const t = 'transparent'

	const styles = { width: 0, height: 0, borderStyle: 'solid' }

	switch (direction.value) {
		case 'top':
			return {
				...styles,
				borderWidth: `0 ${w / 2}px ${h}px ${w / 2}px`,
				borderColor: `${t} ${t} ${c} ${t}`,
			}
		case 'bottom':
			return {
				...styles,
				borderWidth: `${h}px ${w / 2}px 0 ${w / 2}px`,
				borderColor: `${c} ${t} ${t} ${t}`,
			}
		case 'left':
			return {
				...styles,
				borderWidth: `${h / 2}px ${w}px ${h / 2}px 0`,
				borderColor: `${t} ${c} ${t} ${t}`,
			}
		case 'right':
			return {
				...styles,
				borderWidth: `${h / 2}px 0 ${h / 2}px ${w}px`,
				borderColor: `${t} ${t} ${t} ${c}`,
			}
	}
})

const cssOutput = computed(() => {
	const s = triangleStyle.value
	return `border-width: ${s.borderWidth};
border-color: ${s.borderColor};`
})

function copy() {
	const css = `width: 0;\nheight: 0;\nborder-style: solid;\n${cssOutput.value}`
	navigator.clipboard.writeText(css)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1000px;
	margin: 0 auto;
}
.tool-header {
	margin-bottom: 2rem;
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	color: var(--text-secondary);

	&:hover {
		color: var(--accent);
	}
}

.generator-grid {
	display: grid;
	grid-template-columns: 300px minmax(0, 1fr);
	gap: 2rem;

	@media (max-width: 768px) {
		grid-template-columns: minmax(0, 1fr);
	}
}

.controls-panel {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);

	h3 {
		margin-bottom: 1.5rem;
		border-bottom: 1px solid var(--border);
		padding-bottom: 0.5rem;
		font-size: 1.1rem;
	}
}

.control-group {
	margin-bottom: 1.5rem;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-size: 0.9rem;
		font-weight: 500;
	}
	input[type='range'] {
		width: 100%;
	}
}

.direction-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 0.5rem;

	button {
		padding: 0.5rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: 4px;
		cursor: pointer;
		color: var(--text-secondary);
		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}
	}
}

.color-row {
	display: flex;
	gap: 0.5rem;
	input[type='color'] {
		width: 40px;
		height: 40px;
		border: none;
		cursor: pointer;
	}
	input[type='text'] {
		flex: 1;
		padding: 0.5rem;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
		border-radius: 4px;
	}
}

.preview-panel {
	display: flex;
	flex-direction: column;
	gap: 1.5rem;
}

.canvas {
	min-width: 0;
	overflow: auto;
	flex: 1;
	min-height: 300px;
	background-image:
		linear-gradient(45deg, #ccc 25%, transparent 25%),
		linear-gradient(135deg, #ccc 25%, transparent 25%),
		linear-gradient(45deg, transparent 75%, #ccc 75%),
		linear-gradient(135deg, transparent 75%, #ccc 75%);
	background-size: 20px 20px;
	background-position:
		0 0,
		10px 0,
		10px -10px,
		0px 10px;
	background-color: var(--text-secondary);
	border-radius: var(--radius-lg);
	display: flex;
	align-items: center;
	justify-content: center;
	border: 1px solid var(--border);
}

.code-box {
	min-width: 0;
	max-width: 100%;
	padding-top: 3rem;
	background: #1e1e1e;
	color: #fff;
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	position: relative;

	h4 {
		color: #888;
		margin-bottom: 0.5rem;
		font-size: 0.8rem;
		text-transform: uppercase;
	}
	pre {
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		font-family: monospace;
		line-height: 1.5;
		color: #a5d6ff;
		margin: 0;
	}
	.btn-copy {
		position: absolute;
		top: 1rem;
		right: 1rem;
		background: rgba(255, 255, 255, 0.1);
		border: none;
		color: #ffffff;
		padding: 0.25rem 0.75rem;
		border-radius: 4px;
		cursor: pointer;
		&:hover {
			background: rgba(255, 255, 255, 0.2);
		}
	}
}
</style>
