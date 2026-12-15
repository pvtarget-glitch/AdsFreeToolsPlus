<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📏 Unit Converter</h1>
			<p>Convert between common units of measurement</p>
		</header>

		<div class="tool-content">
			<div class="category-selector">
				<button
					v-for="cat in categories"
					:key="cat"
					:class="{ active: currentCategory === cat }"
					@click="setCategory(cat)"
				>
					{{ cat }}
				</button>
			</div>

			<div class="converter-box">
				<div class="conversion-row">
					<div class="input-group">
						<input type="number" v-model="value1" @input="convert(1)" />
						<select v-model="unit1" @change="convert(1)">
							<option v-for="u in currentUnits" :key="u" :value="u">
								{{ u }}
							</option>
						</select>
					</div>

					<div class="equals">=</div>

					<div class="input-group">
						<input type="number" v-model="value2" @input="convert(2)" />
						<select v-model="unit2" @change="convert(1)">
							<option v-for="u in currentUnits" :key="u" :value="u">
								{{ u }}
							</option>
						</select>
					</div>
				</div>
			</div>

			<div class="formula-box">
				<h3>Formula</h3>
				<p v-if="currentCategory !== 'Temperature'">
					1 {{ unit1 }} = {{ getRate(unit1, unit2) }} {{ unit2 }}
				</p>
				<p v-else>
					{{ getTempFormula(unit1, unit2) }}
				</p>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref, watch } from 'vue'

const categories = ['Length', 'Weight', 'Volume', 'Temperature', 'Time', 'Area']
const currentCategory = ref('Length')
const value1 = ref(1)
const value2 = ref(1)
const unit1 = ref('Meter')
const unit2 = ref('Foot')

// Conversion rates relative to a base unit (e.g. Meter for Length)
const rates = {
	Length: {
		Meter: 1,
		Kilometer: 1000,
		Centimeter: 0.01,
		Millimeter: 0.001,
		Mile: 1609.34,
		Yard: 0.9144,
		Foot: 0.3048,
		Inch: 0.0254,
	},
	Weight: {
		Kilogram: 1,
		Gram: 0.001,
		Milligram: 0.000001,
		MetricTon: 1000,
		Pound: 0.453592,
		Ounce: 0.0283495,
	},
	Volume: {
		Liter: 1,
		Milliliter: 0.001,
		CubicMeter: 1000,
		Gallon: 3.78541,
		Quart: 0.946353,
		Pint: 0.473176,
		Cup: 0.24,
	},
	Time: {
		Second: 1,
		Minute: 60,
		Hour: 3600,
		Day: 86400,
		Week: 604800,
		Year: 31536000,
	},
	Area: {
		SquareMeter: 1,
		SquareKilometer: 1000000,
		Hectare: 10000,
		SquareMile: 2589988,
		Acre: 4046.86,
		SquareFoot: 0.092903,
	},
}

const currentUnits = computed(() => {
	if (currentCategory.value === 'Temperature')
		return ['Celsius', 'Fahrenheit', 'Kelvin']
	return Object.keys(rates[currentCategory.value])
})

function setCategory(cat) {
	currentCategory.value = cat
	// Set defaults
	unit1.value = currentUnits.value[0]
	unit2.value = currentUnits.value[1] || currentUnits.value[0]
	value1.value = 1
	convert(1)
}

function convert(dir) {
	if (currentCategory.value === 'Temperature') {
		convertTemp(dir)
		return
	}

	const r = rates[currentCategory.value]
	const baseValue =
		dir === 1 ? value1.value * r[unit1.value] : value2.value * r[unit2.value]

	if (dir === 1) {
		value2.value = Number((baseValue / r[unit2.value]).toFixed(6))
	} else {
		value1.value = Number((baseValue / r[unit1.value]).toFixed(6))
	}
}

function convertTemp(dir) {
	const val = dir === 1 ? value1.value : value2.value
	const from = dir === 1 ? unit1.value : unit2.value
	const to = dir === 1 ? unit2.value : unit1.value
	let res

	if (from === to) res = val
	else if (from === 'Celsius' && to === 'Fahrenheit') res = (val * 9) / 5 + 32
	else if (from === 'Celsius' && to === 'Kelvin') res = val + 273.15
	else if (from === 'Fahrenheit' && to === 'Celsius') res = ((val - 32) * 5) / 9
	else if (from === 'Fahrenheit' && to === 'Kelvin')
		res = ((val - 32) * 5) / 9 + 273.15
	else if (from === 'Kelvin' && to === 'Celsius') res = val - 273.15
	else if (from === 'Kelvin' && to === 'Fahrenheit')
		res = ((val - 273.15) * 9) / 5 + 32

	if (dir === 1) value2.value = Number(res.toFixed(4))
	else value1.value = Number(res.toFixed(4))
}

function getRate(u1, u2) {
	const r = rates[currentCategory.value]
	return (r[u1] / r[u2]).toFixed(6)
}

function getTempFormula(u1, u2) {
	if (u1 === 'Celsius' && u2 === 'Fahrenheit') return '(°C × 9/5) + 32 = °F'
	if (u1 === 'Fahrenheit' && u2 === 'Celsius') return '(°F − 32) × 5/9 = °C'
	return 'Complex formula'
}

// Watch category change to reset units
watch(currentCategory, () => convert(1))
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

.category-selector {
	display: flex;
	flex-wrap: wrap;
	gap: 0.5rem;
	margin-bottom: 2rem;

	button {
		background: var(--bg-tertiary);
		color: var(--text-secondary);
		border: 1px solid var(--border);

		&.active {
			background: var(--accent);
			border-color: var(--accent);
			color: var(--on-accent);
		}

		&:hover:not(.active) {
			background: var(--bg-secondary);
			color: var(--text-primary);
		}
	}
}

.converter-box {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	margin-bottom: 2rem;
}

.conversion-row {
	display: flex;
	align-items: center;
	gap: 1rem;

	@media (max-width: 600px) {
		flex-direction: column;
	}
}

.input-group {
	flex: 1;
	width: 100%;
	display: flex;
	flex-direction: column;
	gap: 0.5rem;

	input {
		width: 100%;
		padding: 1rem;
		font-size: 1.5rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		color: var(--text-primary);
	}

	select {
		padding: 0.5rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		color: var(--text-secondary);
	}
}

.equals {
	font-size: 2rem;
	color: var(--text-tertiary);
}

.formula-box {
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: var(--radius-md);
	text-align: center;
	h3 {
		font-size: 0.9rem;
		margin-bottom: 0.5rem;
		color: var(--text-secondary);
	}
	p {
		font-size: 1.1rem;
		font-weight: 500;
		font-family: monospace;
	}
}
</style>
