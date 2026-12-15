<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📦 Flexbox Playground</h1>
			<p>Visualize and generate CSS Flexbox layouts</p>
		</header>

		<div class="tool-content">
			<div class="playground">
				<div class="container" :style="containerStyles">
					<div v-for="n in count" :key="n" class="item">{{ n }}</div>
				</div>
			</div>

			<div class="controls-panel">
				<div class="control-row">
					<label>Direction</label>
					<div class="btn-group">
						<button
							v-for="v in ['row', 'column']"
							:key="v"
							:class="{ active: direction === v }"
							@click="direction = v"
						>
							{{ v }}
						</button>
					</div>
				</div>

				<div class="control-row">
					<label>Justify Content</label>
					<select v-model="justify">
						<option value="flex-start">flex-start</option>
						<option value="center">center</option>
						<option value="flex-end">flex-end</option>
						<option value="space-between">space-between</option>
						<option value="space-around">space-around</option>
						<option value="space-evenly">space-evenly</option>
					</select>
				</div>

				<div class="control-row">
					<label>Align Items</label>
					<select v-model="align">
						<option value="stretch">stretch</option>
						<option value="flex-start">flex-start</option>
						<option value="center">center</option>
						<option value="flex-end">flex-end</option>
						<option value="baseline">baseline</option>
					</select>
				</div>

				<div class="control-row">
					<label>Items: {{ count }}</label>
					<input type="range" v-model.number="count" min="1" max="10" />
				</div>
			</div>

			<div class="code-box">
				<pre>
.container {
  display: flex;
  flex-direction: {{ direction }};
  justify-content: {{ justify }};
  align-items: {{ align }};
}</pre
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const direction = ref('row')
const justify = ref('center')
const align = ref('center')
const count = ref(3)

const containerStyles = computed(() => ({
	flexDirection: direction.value,
	justifyContent: justify.value,
	alignItems: align.value,
}))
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
	height: 300px;
	margin-bottom: 2rem;
	overflow: hidden;

	.container {
		display: flex;
		height: 100%;
		padding: 1rem;
		gap: 1rem;

		.item {
			width: 60px;
			height: 60px;
			background: var(--accent);
			color: var(--on-accent);
			display: flex;
			align-items: center;
			justify-content: center;
			font-size: 1.5rem;
			font-weight: 700;
			border-radius: 8px;
			box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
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

.btn-group {
	display: flex;
	gap: 0.5rem;
	button {
		flex: 1;
		padding: 0.5rem;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
		border-radius: 4px;
		cursor: pointer;
		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}
	}
}

.code-box {
	background: #1e1e1e;
	color: #fff;
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	font-family: monospace;
	line-height: 1.5;
}
</style>
