<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>💸 Tip Calculator</h1>
			<p>Quickly calculate tips and split bills</p>
		</header>

		<div class="tool-content">
			<div class="calc-box">
				<div class="input-section">
					<div class="input-group">
						<label>Bill Amount</label>
						<div class="input-wrapper">
							<span class="prefix">$</span>
							<input type="number" v-model.number="bill" placeholder="0.00" />
						</div>
					</div>

					<div class="input-group">
						<label>Tip Percentage</label>
						<div class="tip-grid">
							<button
								v-for="p in [10, 15, 18, 20]"
								:key="p"
								:class="{ active: tipPercent === p }"
								@click="tipPercent = p"
							>
								{{ p }}%
							</button>
							<div class="custom-tip">
								<input
									type="number"
									v-model.number="tipPercent"
									placeholder="Custom"
								/>
								<span class="suffix">%</span>
							</div>
						</div>
					</div>

					<div class="input-group">
						<label>Number of People</label>
						<div class="people-control">
							<button @click="people = Math.max(1, people - 1)">-</button>
							<input type="number" v-model.number="people" min="1" />
							<button @click="people++">+</button>
						</div>
					</div>
				</div>

				<div class="result-section">
					<div class="result-row">
						<div class="label">
							<span>Tip Amount</span>
							<small>/ person</small>
						</div>
						<div class="value">${{ tipPerPerson }}</div>
					</div>

					<div class="result-row total">
						<div class="label">
							<span>Total</span>
							<small>/ person</small>
						</div>
						<div class="value">${{ totalPerPerson }}</div>
					</div>

					<div class="grand-total">
						<span>Grand Total: ${{ grandTotal }}</span>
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

const bill = ref(0)
const tipPercent = ref(15)
const people = ref(1)

const tipAmount = computed(() => (bill.value * tipPercent.value) / 100)
const grandTotal = computed(() => (bill.value + tipAmount.value).toFixed(2))
const tipPerPerson = computed(() => (tipAmount.value / people.value).toFixed(2))
const totalPerPerson = computed(() =>
	((bill.value + tipAmount.value) / people.value).toFixed(2),
)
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

.calc-box {
	background: var(--bg-secondary);
	border-radius: 20px;
	padding: 2rem;
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 2rem;
	border: 1px solid var(--border);
	box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);

	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
}

.input-section {
	.input-group {
		margin-bottom: 2rem;
	}
	label {
		display: block;
		color: var(--text-secondary);
		margin-bottom: 0.5rem;
		font-weight: 600;
		font-size: 0.9rem;
	}
}

.input-wrapper {
	position: relative;
	input {
		width: 100%;
		padding: 0.75rem 1rem 0.75rem 2rem;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
		font-size: 1.2rem;
		font-weight: 700;
		text-align: right;
	}
	.prefix {
		position: absolute;
		left: 1rem;
		top: 50%;
		transform: translateY(-50%);
		color: var(--text-tertiary);
		font-weight: 700;
	}
}

.tip-grid {
	display: grid;
	grid-template-columns: repeat(3, 1fr);
	gap: 0.75rem;

	button {
		padding: 0.75rem;
		background: var(--accent);
		color: var(--on-accent);
		border: none;
		border-radius: 6px;
		font-weight: 700;
		font-size: 1.1rem;
		cursor: pointer;
		transition: 0.2s;

		&.active,
		&:hover {
			box-shadow: 0 0 0 2px var(--bg-secondary), 0 0 0 4px var(--accent);
			transform: translateY(-2px);
		}
	}

	.custom-tip {
		position: relative;
		input {
			width: 100%;
			height: 100%;
			padding: 0 1.5rem 0 0.5rem;
			text-align: right;
			border-radius: 6px;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
			font-weight: 700;
		}
		.suffix {
			position: absolute;
			right: 0.5rem;
			top: 50%;
			transform: translateY(-50%);
			color: var(--text-tertiary);
			font-weight: 600;
		}
	}
}

.people-control {
	display: flex;
	align-items: center;
	gap: 1rem;

	button {
		width: 40px;
		height: 40px;
		border-radius: 50%;
		border: none;
		background: var(--accent-light);
		color: var(--accent);
		font-size: 1.5rem;
		cursor: pointer;
		display: flex;
		align-items: center;
		justify-content: center;
		&:hover {
			background: var(--accent);
			color: var(--on-accent);
		}
	}
	input {
		flex: 1;
		text-align: center;
		padding: 0.5rem;
		background: transparent;
		border: none;
		font-size: 1.5rem;
		font-weight: 700;
		color: var(--text-primary);
	}
}

.result-section {
	background: var(--accent);
	border-radius: 16px;
	padding: 2rem;
	color: var(--on-accent);
	display: flex;
	flex-direction: column;
	justify-content: space-between;
}

.result-row {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 2rem;

	.label {
		span {
			display: block;
			font-weight: 600;
		}
		small {
			font-size: 0.8rem;
			color: var(--on-accent);
		}
	}

	.value {
		font-size: 2.5rem;
		font-weight: 800;
		color: var(--on-accent);
	}

	&.total .value {
		font-size: 3.5rem;
		color: var(--on-accent);
	}
}

.grand-total {
	text-align: center;
	margin-top: 2rem;
	padding-top: 1rem;
	border-top: 1px solid rgba(255, 255, 255, 0.2);
	font-size: 1.1rem;
	font-weight: 600;
	opacity: 0.9;
}
</style>
