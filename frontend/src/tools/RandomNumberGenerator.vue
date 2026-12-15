<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎲 Random Number Generator</h1>
			<p>Generate true random numbers within a range</p>
		</header>

		<div class="tool-content">
			<div class="generator-box">
				<div class="result-display" :class="{ pop: animating }">
					{{ result !== null ? result : '?' }}
				</div>

				<div class="controls">
					<div class="range-inputs">
						<div class="input-group">
							<label>Min</label>
							<input type="number" v-model.number="min" />
						</div>
						<div class="input-group">
							<label>Max</label>
							<input type="number" v-model.number="max" />
						</div>
					</div>

					<button @click="generate" class="btn btn-lg">Generate Number</button>
				</div>
			</div>

			<div class="history-section" v-if="history.length">
				<h3>History</h3>
				<div class="history-list">
					<span
						v-for="(num, index) in history"
						:key="index"
						class="history-item"
						>{{ num }}</span
					>
				</div>
				<button @click="history = []" class="btn-clear">Clear History</button>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const min = ref(1)
const max = ref(100)
const result = ref(null)
const history = ref([])
const animating = ref(false)

function generate() {
	if (min.value > max.value) {
		const temp = min.value
		min.value = max.value
		max.value = temp
	}

	animating.value = true
	setTimeout(() => (animating.value = false), 200)

	const num =
		Math.floor(Math.random() * (max.value - min.value + 1)) + min.value
	result.value = num
	history.value.unshift(num)
	if (history.value.length > 20) history.value.pop()
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 600px;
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

.generator-box {
	background: var(--bg-secondary);
	border-radius: 20px;
	padding: 3rem;
	text-align: center;
	border: 1px solid var(--border);
	box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
	margin-bottom: 2rem;
}

.result-display {
	font-size: 6rem;
	font-weight: 800;
	color: var(--accent);
	margin-bottom: 2rem;
	min-height: 120px;
	display: flex;
	align-items: center;
	justify-content: center;
	transition: transform 0.1s;

	&.pop {
		transform: scale(1.2);
	}
}

.range-inputs {
	display: flex;
	gap: 1rem;
	margin-bottom: 2rem;

	.input-group {
		flex: 1;
		text-align: left;
		label {
			display: block;
			font-weight: 600;
			margin-bottom: 0.5rem;
			color: var(--text-secondary);
		}
		input {
			width: 100%;
			padding: 1rem;
			font-size: 1.2rem;
			border-radius: 8px;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
			text-align: center;
			font-weight: 700;
		}
	}
}

.btn-lg {
	width: 100%;
	padding: 1.2rem;
	font-size: 1.2rem;
	border-radius: 12px;
}

.history-section {
	text-align: center;
	h3 {
		font-size: 1rem;
		color: var(--text-secondary);
		margin-bottom: 1rem;
	}
	.history-list {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		justify-content: center;
		margin-bottom: 1rem;
	}
	.history-item {
		padding: 0.5rem 1rem;
		background: var(--bg-tertiary);
		border-radius: 20px;
		font-weight: 600;
		font-size: 0.9rem;
		border: 1px solid var(--border);
	}
	.btn-clear {
		background: none;
		border: none;
		color: var(--text-tertiary);
		cursor: pointer;
		text-decoration: underline;
		&:hover {
			color: var(--error);
		}
	}
}
</style>
