<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>💰 Loan Calculator</h1>
			<p>Estimate monthly payments and total interest</p>
		</header>

		<div class="tool-content">
			<div class="calc-grid">
				<div class="inputs">
					<div class="input-group">
						<label>Loan Amount ($)</label>
						<input type="number" v-model="amount" placeholder="e.g. 25000" />
					</div>

					<div class="input-group">
						<label>Interest Rate (%)</label>
						<input
							type="number"
							v-model="rate"
							step="0.1"
							placeholder="e.g. 4.5"
						/>
					</div>

					<div class="input-group">
						<label>Loan Term (Years)</label>
						<input type="number" v-model="years" placeholder="e.g. 5" />
						<div class="quick-select">
							<button @click="years = 15">15y</button>
							<button @click="years = 30">30y</button>
						</div>
					</div>
				</div>

				<div class="results" v-if="isValid">
					<div class="monthly-card">
						<h3>Monthly Payment</h3>
						<div class="amount">${{ monthlyPayment }}</div>
					</div>

					<div class="summary-list">
						<div class="summary-item">
							<span>Total Principal</span>
							<strong>${{ formatMoney(amount) }}</strong>
						</div>
						<div class="summary-item">
							<span>Total Interest</span>
							<strong class="text-error">${{ totalInterest }}</strong>
						</div>
						<div class="divider"></div>
						<div class="summary-item total">
							<span>Total Cost</span>
							<strong>${{ totalPayment }}</strong>
						</div>
					</div>
				</div>

				<div v-else class="placeholder">Enter loan details to see results</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>Financial data is never sent to any server.</span>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const amount = ref(10000)
const rate = ref(5)
const years = ref(5)

const isValid = computed(
	() => amount.value > 0 && rate.value > 0 && years.value > 0,
)

const monthlyPayment = computed(() => {
	const r = rate.value / 100 / 12
	const n = years.value * 12
	const p = (amount.value * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1)
	return formatMoney(p.toFixed(2))
})

const totalPayment = computed(() => {
	const r = rate.value / 100 / 12
	const n = years.value * 12
	const p = (amount.value * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1)
	return formatMoney((p * n).toFixed(2))
})

const totalInterest = computed(() => {
	const r = rate.value / 100 / 12
	const n = years.value * 12
	const p = (amount.value * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1)
	return formatMoney((p * n - amount.value).toFixed(2))
})

function formatMoney(num) {
	return Number(num).toLocaleString('en-US')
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

.calc-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 2rem;
	margin-bottom: 2rem;

	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
}

.inputs {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);

	.input-group {
		margin-bottom: 1.5rem;
		label {
			display: block;
			margin-bottom: 0.5rem;
			font-weight: 600;
			color: var(--text-secondary);
		}
		input {
			width: 100%;
			padding: 1rem;
			background: var(--bg-tertiary);
			border: 1px solid var(--border);
			border-radius: var(--radius-md);
			font-size: 1.1rem;
			color: var(--text-primary);
		}
	}
}

.quick-select {
	display: flex;
	gap: 0.5rem;
	margin-top: 0.5rem;
	button {
		font-size: 0.8rem;
		padding: 0.25rem 0.75rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: 4px;
		color: var(--text-secondary);
		cursor: pointer;
		&:hover {
			border-color: var(--accent);
			color: var(--accent);
		}
	}
}

.results {
	background: var(--bg-tertiary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
}

.monthly-card {
	text-align: center;
	margin-bottom: 2rem;
	h3 {
		color: var(--text-secondary);
		font-size: 0.9rem;
		text-transform: uppercase;
		letter-spacing: 1px;
		margin-bottom: 0.5rem;
	}
	.amount {
		font-size: 3.5rem;
		font-weight: 800;
		color: var(--accent);
	}
}

.summary-list {
	.summary-item {
		display: flex;
		justify-content: space-between;
		margin-bottom: 1rem;
		font-size: 1rem;
	}
	.divider {
		height: 1px;
		background: var(--border);
		margin: 1rem 0;
	}
	.total {
		font-size: 1.2rem;
	}
	.text-error {
		color: var(--error);
	}
}

.placeholder {
	display: flex;
	align-items: center;
	justify-content: center;
	background: var(--bg-tertiary);
	border-radius: var(--radius-lg);
	color: var(--text-tertiary);
	font-style: italic;
}

.privacy-note {
	background: var(--bg-secondary);
	padding: 1rem;
	border-radius: var(--radius-md);
	display: flex;
	gap: 0.5rem;
	align-items: center;
	font-size: 0.9rem;
	color: var(--text-secondary);
}
</style>
