<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🤔 Decision Maker</h1>
			<p>Can't decide? Let the algorithm choose for you!</p>
		</header>

		<div class="tool-content">
			<div class="input-area" v-if="!result">
				<label>Enter your options (one per line)</label>
				<textarea
					v-model="input"
					placeholder="Pizza&#10;Burgers&#10;Sushi&#10;Salad"
				></textarea>

				<div class="presets">
					<button @click="input = 'Yes\nNo'" class="tag">Yes / No</button>
					<button @click="input = 'Heads\nTails'" class="tag">
						Heads / Tails
					</button>
					<button @click="input = 'Truth\nDare'" class="tag">
						Truth / Dare
					</button>
				</div>

				<button @click="decide" class="btn btn-lg" :disabled="!options.length">
					✨ Decide For Me
				</button>
			</div>

			<div class="result-area" v-else>
				<div class="winner-card">
					<span class="trophy">🏆</span>
					<h2>The winner is</h2>
					<div class="winner-text">{{ result }}</div>
				</div>

				<div class="actions">
					<button @click="decide" class="btn">Try Again</button>
					<button @click="result = null" class="btn btn-outline">
						Edit Options
					</button>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const result = ref(null)

const options = computed(() => {
	return input.value
		.split('\n')
		.map(l => l.trim())
		.filter(l => l.length > 0)
})

function decide() {
	if (options.value.length === 0) return

	// Add a small delay for "thinking" effect could be added here
	const randomIndex = Math.floor(Math.random() * options.value.length)
	result.value = options.value[randomIndex]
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

.input-area {
	textarea {
		width: 100%;
		height: 200px;
		padding: 1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		font-size: 1.1rem;
		line-height: 1.6;
		margin-bottom: 1rem;

		&:focus {
			outline: none;
			border-color: var(--accent);
		}
	}
}

.presets {
	display: flex;
	gap: 0.5rem;
	margin-bottom: 2rem;

	.tag {
		padding: 0.25rem 0.75rem;
		border-radius: 20px;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		color: var(--text-secondary);
		font-size: 0.8rem;
		cursor: pointer;
		&:hover {
			background: var(--bg-secondary);
			color: var(--accent);
			border-color: var(--accent);
		}
	}
}

.btn-lg {
	width: 100%;
	padding: 1.2rem;
	font-size: 1.2rem;
	font-weight: 700;
	border-radius: 12px;
}

.result-area {
	text-align: center;
	animation: fadeIn 0.5s ease;
}

.winner-card {
	background: var(--bg-secondary);
	padding: 3rem;
	border-radius: 20px;
	border: 1px solid var(--border);
	margin-bottom: 2rem;
	box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);

	.trophy {
		font-size: 4rem;
		display: block;
		margin-bottom: 1rem;
	}
	h2 {
		font-size: 1.2rem;
		color: var(--text-secondary);
		margin-bottom: 1rem;
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	.winner-text {
		font-size: 2.5rem;
		font-weight: 800;
		color: var(--accent);
	}
}

.actions {
	display: flex;
	gap: 1rem;
	justify-content: center;
}

@keyframes fadeIn {
	from {
		opacity: 0;
		transform: translateY(20px);
	}
	to {
		opacity: 1;
		transform: translateY(0);
	}
}
</style>
