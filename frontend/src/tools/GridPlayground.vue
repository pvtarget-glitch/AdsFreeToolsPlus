<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🕸️ CSS Grid Playground</h1>
			<p>Interactive tool to learn CSS Grid Layout</p>
		</header>

		<div class="tool-content">
			<div class="playground">
				<div class="grid-container" tabindex="0" role="region" aria-label="Grid preview" :style="gridStyles">
					<div v-for="n in count" :key="n" class="grid-item">{{ n }}</div>
				</div>
			</div>

			<div class="controls-panel">
				<div class="control-row">
					<label>Grid Columns: {{ cols }}</label>
					<input type="range" v-model.number="cols" min="1" max="6" />
				</div>

				<div class="control-row">
					<label>Gap: {{ gap }}px</label>
					<input type="range" v-model.number="gap" min="0" max="50" />
				</div>

				<div class="control-row">
					<label>Items: {{ count }}</label>
					<input type="range" v-model.number="count" min="1" max="12" />
				</div>

				<div class="control-row">
					<label>Align Items</label>
					<select v-model="alignItems">
						<option value="stretch">stretch</option>
						<option value="center">center</option>
						<option value="start">start</option>
						<option value="end">end</option>
					</select>
				</div>

				<div class="control-row">
					<label>Justify Items</label>
					<select v-model="justifyItems">
						<option value="stretch">stretch</option>
						<option value="center">center</option>
						<option value="start">start</option>
						<option value="end">end</option>
					</select>
				</div>
			</div>

			<div class="code-box">
				<pre>
.grid-container {
  display: grid;
  grid-template-columns: repeat({{ cols }}, 1fr);
  gap: {{ gap }}px;
  align-items: {{ alignItems }};
  justify-items: {{ justifyItems }};
}</pre
				>
				<button @click="copy" class="btn-copy">Copy CSS</button>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const cols = ref(3)
const gap = ref(10)
const count = ref(6)
const alignItems = ref('stretch')
const justifyItems = ref('stretch')

const gridStyles = computed(() => ({
	display: 'grid',
	gridTemplateColumns: `repeat(${cols.value}, 1fr)`,
	gap: `${gap.value}px`,
	alignItems: alignItems.value,
	justifyItems: justifyItems.value,
}))

function copy() {
	const css = `.grid-container {\n  display: grid;\n  grid-template-columns: repeat(${cols.value}, 1fr);\n  gap: ${gap.value}px;\n  align-items: ${alignItems.value};\n  justify-items: ${justifyItems.value};\n}`
	navigator.clipboard.writeText(css)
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
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	&:hover {
		color: var(--accent);
	}
}

.playground {
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 1rem;
	margin-bottom: 2rem;
	min-height: 300px;

	.grid-container {
		overflow: auto;
		height: 100%;
		min-height: 250px;

		.grid-item {
			background: var(--accent);
			color: var(--on-accent);
			display: flex;
			align-items: center;
			justify-content: center;
			font-size: 1.5rem;
			font-weight: 700;
			border-radius: 8px;
			min-height: 50px;
			box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
		}
	}
}

.controls-panel {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1.5rem;
	margin-bottom: 2rem;
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);

	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
		font-size: 0.9rem;
	}
	select,
	input {
		width: 100%;
		padding: 0.5rem;
		border-radius: 6px;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
	}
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

	pre {
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		margin: 0;
		font-family: monospace;
		line-height: 1.5;
		color: #a5d6ff;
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
