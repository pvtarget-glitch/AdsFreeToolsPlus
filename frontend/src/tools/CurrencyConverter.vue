<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>💱 Simple Currency Converter</h1>
			<p>Manual rate converter (Privacy focused - no external API calls)</p>
		</header>

		<div class="tool-content">
			<div class="converter-card">
				<div class="rate-input">
					<label>Exchange Rate (1 From = ? To)</label>
					<input type="number" v-model="rate" step="0.01" />
				</div>

				<div class="conversion-row">
					<div class="input-group">
						<label>From Amount</label>
						<input type="number" v-model="from" @input="calcTo" />
					</div>
					<div class="equals">=</div>
					<div class="input-group">
						<label>To Amount</label>
						<input type="number" v-model="to" @input="calcFrom" />
					</div>
				</div>
			</div>

			<div class="info-box">
				<h3>Why manual rate?</h3>
				<p>
					Most currency tools track your location and queries. This tool
					calculates strictly in your browser. You can get the current rate from
					Google and paste it here.
				</p>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const rate = ref(0.92) // Default USD to EUR approx
const from = ref(100)
const to = ref(92)

function calcTo() {
	to.value = (from.value * rate.value).toFixed(2)
}
function calcFrom() {
	from.value = (to.value / rate.value).toFixed(2)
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

.converter-card {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
}

.rate-input {
	margin-bottom: 2rem;
	text-align: center;
	label {
		display: block;
		margin-bottom: 0.5rem;
		color: var(--text-secondary);
	}
	input {
		width: 150px;
		padding: 0.5rem;
		text-align: center;
		font-size: 1.2rem;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
	}
}

.conversion-row {
	display: flex;
	align-items: center;
	gap: 1rem;
}

.input-group {
	flex: 1;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-size: 0.9rem;
		font-weight: 600;
	}
	input {
		width: 100%;
		padding: 1rem;
		font-size: 1.5rem;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
		font-weight: 700;
	}
}

.equals {
	font-size: 2rem;
	color: var(--text-tertiary);
	padding-top: 1.5rem;
}

.info-box {
	margin-top: 2rem;
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);

	h3 {
		font-size: 1rem;
		margin-bottom: 0.5rem;
	}
	p {
		font-size: 0.9rem;
		color: var(--text-secondary);
		line-height: 1.5;
	}
}

@media (max-width: $mobile) {
	.conversion-row {
		flex-direction: column;

		.equals {
			padding-top: 0;
		}

		.input-group {
			width: 100%;
		}
	}
}
</style>
