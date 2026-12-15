<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>% Percentage Calculator</h1>
			<p>Calculate percentages for any situation</p>
		</header>

		<div class="tool-content">
			<div class="calculators-grid">
				<!-- Calc 1 -->
				<div class="calc-card">
					<div class="question">
						What is
						<input type="number" v-model="v1_percent" placeholder="X" />
						% of
						<input type="number" v-model="v1_total" placeholder="Y" />
						?
					</div>
					<div class="answer">
						Result: <strong>{{ result1 }}</strong>
					</div>
				</div>

				<!-- Calc 2 -->
				<div class="calc-card">
					<div class="question">
						<input type="number" v-model="v2_part" placeholder="X" />
						is what % of
						<input type="number" v-model="v2_total" placeholder="Y" />
						?
					</div>
					<div class="answer">
						Result: <strong>{{ result2 }}%</strong>
					</div>
				</div>

				<!-- Calc 3 -->
				<div class="calc-card">
					<div class="question">
						What is the change from
						<input type="number" v-model="v3_from" placeholder="From" />
						to
						<input type="number" v-model="v3_to" placeholder="To" />
						?
					</div>
					<div class="answer">
						Result:
						<strong :class="result3Class"
							>{{ result3 > 0 ? '+' : '' }}{{ result3 }}%</strong
						>
					</div>
				</div>
			</div>

			<div class="info-box">
				<h3>Common Uses</h3>
				<ul>
					<li><strong>Tips:</strong> 15% of $50 = $7.50</li>
					<li><strong>Discounts:</strong> 20% off $100 = $20 saving</li>
					<li><strong>Growth:</strong> From 100 to 150 = +50% increase</li>
				</ul>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const v1_percent = ref('')
const v1_total = ref('')

const v2_part = ref('')
const v2_total = ref('')

const v3_from = ref('')
const v3_to = ref('')

const result1 = computed(() => {
	if (!v1_percent.value || !v1_total.value) return '0'
	return ((v1_percent.value / 100) * v1_total.value).toFixed(2)
})

const result2 = computed(() => {
	if (!v2_part.value || !v2_total.value) return '0'
	return ((v2_part.value / v2_total.value) * 100).toFixed(2)
})

const result3 = computed(() => {
	if (!v3_from.value || !v3_to.value) return '0'
	const diff = v3_to.value - v3_from.value
	return ((diff / v3_from.value) * 100).toFixed(2)
})

const result3Class = computed(() => {
	if (result3.value > 0) return 'text-success'
	if (result3.value < 0) return 'text-error'
	return ''
})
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

.calculators-grid {
	display: flex;
	flex-direction: column;
	gap: 1.5rem;
	margin-bottom: 2rem;
}

.calc-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	padding: 1.5rem;
	border-radius: var(--radius-lg);

	.question {
		font-size: 1.1rem;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		margin-bottom: 1rem;

		input {
			width: 100px;
			padding: 0.5rem;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
			border-radius: var(--radius-sm);
			text-align: center;
			font-weight: 600;
			&:focus {
				border-color: var(--accent);
				outline: none;
			}
		}
	}

	.answer {
		background: var(--bg-tertiary);
		padding: 1rem;
		border-radius: var(--radius-md);
		font-size: 1.2rem;

		strong {
			color: var(--accent);
			font-size: 1.4rem;
			margin-left: 0.5rem;
		}
		.text-success {
			color: var(--success);
		}
		.text-error {
			color: var(--error);
		}
	}
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	h3 {
		margin-bottom: 1rem;
		font-size: 1rem;
	}
	ul {
		padding-left: 1.5rem;
		li {
			margin-bottom: 0.5rem;
			font-size: 0.9rem;
		}
	}
}
</style>
