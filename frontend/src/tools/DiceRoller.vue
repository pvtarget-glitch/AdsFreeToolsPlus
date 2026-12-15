<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎲 Dice Roller</h1>
			<p>Roll virtual dice for D&D and board games</p>
		</header>

		<div class="tool-content">
			<div class="dice-grid">
				<button
					v-for="d in dice"
					:key="d.type"
					class="die-btn"
					@click="roll(d.type)"
				>
					<span class="die-icon">{{ d.icon }}</span>
					<span class="die-label">D{{ d.type }}</span>
				</button>
			</div>

			<div class="result-area" v-if="result">
				<div class="roll-result">
					<div class="rolled-value">{{ result }}</div>
					<div class="rolled-type">D{{ lastType }}</div>
				</div>
				<button @click="roll(lastType)" class="btn btn-reroll">
					Roll Again
				</button>
			</div>

			<div class="history-log" v-if="history.length">
				<h3>Recent Rolls</h3>
				<div class="log-list">
					<div v-for="(h, i) in history" :key="i" class="log-item">
						<span class="log-type">D{{ h.type }}</span>
						<span class="log-val">{{ h.value }}</span>
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const result = ref(null)
const lastType = ref(20)
const history = ref([])

const dice = [
	{ type: 4, icon: '🔺' },
	{ type: 6, icon: '🎲' },
	{ type: 8, icon: '💠' },
	{ type: 10, icon: '🔟' },
	{ type: 12, icon: '🔷' },
	{ type: 20, icon: '🐲' },
	{ type: 100, icon: '💯' },
]

function roll(sides) {
	lastType.value = sides
	const val = Math.floor(Math.random() * sides) + 1
	result.value = val
	history.value.unshift({ type: sides, value: val })
	if (history.value.length > 10) history.value.pop()
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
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

.dice-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
	gap: 1rem;
	margin-bottom: 3rem;
}

.die-btn {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	padding: 1.5rem 0.5rem;
	border-radius: 12px;
	cursor: pointer;
	transition: all 0.2s;
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 0.5rem;

	&:hover {
		background: var(--bg-tertiary);
		border-color: var(--accent);
		transform: translateY(-4px);
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
	}

	.die-icon {
		font-size: 2rem;
	}
	.die-label {
		font-weight: 700;
		color: var(--text-secondary);
	}
}

.result-area {
	text-align: center;
	background: var(--bg-secondary);
	padding: 3rem;
	border-radius: 20px;
	border: 1px solid var(--border);
	margin-bottom: 2rem;
	animation: popIn 0.3s ease;
}

@keyframes popIn {
	from {
		transform: scale(0.9);
		opacity: 0;
	}
	to {
		transform: scale(1);
		opacity: 1;
	}
}

.roll-result {
	margin-bottom: 2rem;
	.rolled-value {
		font-size: 5rem;
		font-weight: 800;
		color: var(--accent);
		line-height: 1;
	}
	.rolled-type {
		font-size: 1.2rem;
		color: var(--text-tertiary);
		font-weight: 600;
		margin-top: 0.5rem;
	}
}

.btn-reroll {
	padding: 0.8rem 2rem;
	font-size: 1.1rem;
	border-radius: 30px;
}

.history-log {
	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
		color: var(--text-secondary);
		text-align: center;
	}
	.log-list {
		display: flex;
		gap: 0.8rem;
		justify-content: center;
		flex-wrap: wrap;
	}
	.log-item {
		background: var(--bg-tertiary);
		padding: 0.5rem 1rem;
		border-radius: 8px;
		display: flex;
		gap: 0.5rem;
		font-weight: 600;
		border: 1px solid var(--border);
	}
	.log-type {
		color: var(--text-tertiary);
	}
}
</style>
