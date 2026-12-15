<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>⏰ Cron Expression Generator</h1>
			<p>Build and explain cron schedules visually</p>
		</header>

		<div class="tool-content">
			<div class="display-box">
				<div class="cron-string">
					<span :class="{ active: activeTab === 'min' }">{{ min }}</span>
					<span :class="{ active: activeTab === 'hour' }">{{ hour }}</span>
					<span :class="{ active: activeTab === 'day' }">{{ day }}</span>
					<span :class="{ active: activeTab === 'month' }">{{ month }}</span>
					<span :class="{ active: activeTab === 'week' }">{{ week }}</span>
				</div>
				<p class="explanation">{{ humanReadable }}</p>
				<button @click="copy" class="btn-copy">Copy</button>
			</div>

			<div class="editor-tabs">
				<button
					v-for="tab in tabs"
					:key="tab.id"
					:class="{ active: activeTab === tab.id }"
					@click="activeTab = tab.id"
				>
					{{ tab.label }}
				</button>
			</div>

			<div class="editor-panel">
				<div class="quick-options">
					<button @click="setValue('*')">Every {{ activeLabel }} (*)</button>
					<button @click="setValue('*/5')" v-if="activeTab === 'min'">
						Every 5 min
					</button>
					<button @click="setValue('0')">At 0</button>
				</div>

				<div class="custom-input">
					<label>Custom Value:</label>
					<input type="text" v-model="currentValue" @input="updateCurrent" />
				</div>
			</div>

			<div class="presets">
				<h3>Common Schedules</h3>
				<div class="presets-grid">
					<button @click="setCron('0 * * * *')">Hourly</button>
					<button @click="setCron('0 0 * * *')">Daily (Midnight)</button>
					<button @click="setCron('0 0 * * 0')">Weekly (Sunday)</button>
					<button @click="setCron('0 0 1 * *')">Monthly</button>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const min = ref('0')
const hour = ref('*')
const day = ref('*')
const month = ref('*')
const week = ref('*')
const activeTab = ref('min')

const tabs = [
	{ id: 'min', label: 'Minute' },
	{ id: 'hour', label: 'Hour' },
	{ id: 'day', label: 'Day' },
	{ id: 'month', label: 'Month' },
	{ id: 'week', label: 'Week' },
]

const activeLabel = computed(
	() => tabs.find(t => t.id === activeTab.value).label,
)

const currentValue = computed({
	get: () => {
		if (activeTab.value === 'min') return min.value
		if (activeTab.value === 'hour') return hour.value
		if (activeTab.value === 'day') return day.value
		if (activeTab.value === 'month') return month.value
		return week.value
	},
	set: val => {
		if (activeTab.value === 'min') min.value = val
		if (activeTab.value === 'hour') hour.value = val
		if (activeTab.value === 'day') day.value = val
		if (activeTab.value === 'month') month.value = val
		if (activeTab.value === 'week') week.value = val
	},
})

const humanReadable = computed(() => {
	// Simple heuristic description (for demo purposes)
	if (min.value === '*' && hour.value === '*') return 'Every minute'
	if (min.value === '0' && hour.value === '*') return 'Every hour at minute 0'
	if (min.value === '0' && hour.value === '0' && day.value === '*')
		return 'Every day at midnight'
	return `At ${hour.value}:${min.value} on day ${day.value} of month ${month.value}`
})

function setValue(val) {
	currentValue.value = val
}
function updateCurrent(e) {
	currentValue.value = e.target.value
}

function setCron(str) {
	const p = str.split(' ')
	min.value = p[0]
	hour.value = p[1]
	day.value = p[2]
	month.value = p[3]
	week.value = p[4]
}

function copy() {
	navigator.clipboard.writeText(
		`${min.value} ${hour.value} ${day.value} ${month.value} ${week.value}`,
	)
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

.display-box {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	text-align: center;
	margin-bottom: 2rem;
	position: relative;

	.cron-string {
		font-family: monospace;
		font-size: 2.5rem;
		display: flex;
		justify-content: center;
		gap: 1rem;
		margin-bottom: 1rem;

		span {
			cursor: pointer;
			padding: 0.25rem 0.5rem;
			border-radius: 4px;
			&.active {
				background: var(--accent);
				color: var(--on-accent);
			}
		}
	}

	.explanation {
		color: var(--text-secondary);
		font-size: 1.1rem;
	}
	.btn-copy {
		position: absolute;
		top: 1rem;
		right: 1rem;
		padding: 0.5rem 1rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: 4px;
		cursor: pointer;
		color: var(--text-secondary);
		&:hover {
			background: var(--accent);
			color: var(--on-accent);
		}
	}
}

.editor-tabs {
	display: flex;
	gap: 0.5rem;
	margin-bottom: 1rem;
	overflow-x: auto;
	padding-bottom: 0.5rem;

	button {
		flex: 1;
		padding: 0.75rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: 8px;
		cursor: pointer;
		font-weight: 600;
		color: var(--text-secondary);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}
	}
}

.editor-panel {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	margin-bottom: 2rem;

	.quick-options {
		display: flex;
		gap: 0.5rem;
		margin-bottom: 1.5rem;
		button {
			/* Базовый стиль (неактивный) */
			background: var(--bg-tertiary);
			color: var(--text-secondary); /* <--- БЫЛО white, СТАЛО text-secondary */
			border: 1px solid var(--border);

			/* Активный стиль */
			&.active {
				background: var(--accent);
				color: var(--on-accent);
				border-color: var(--accent);
			}

			/* Ховер */
			&:hover:not(.active) {
				background: var(--bg-secondary);
				color: var(--text-primary);
			}
		}
	}

	.custom-input {
		label {
			display: block;
			margin-bottom: 0.5rem;
			font-weight: 600;
		}
		input {
			width: 100%;
			padding: 0.75rem;
			background: var(--bg-tertiary);
			border: 1px solid var(--border);
			border-radius: 4px;
			color: var(--text-primary);
			font-family: monospace;
			font-size: 1.1rem;
		}
	}
}

.presets {
	h3 {
		margin-bottom: 1rem;
		font-size: 1rem;
	}
	.presets-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
		gap: 1rem;
		button {
			/* Базовый стиль (неактивный) */
			background: var(--bg-tertiary);
			color: var(--text-secondary); /* <--- БЫЛО white, СТАЛО text-secondary */
			border: 1px solid var(--border);

			/* Активный стиль */
			&.active {
				background: var(--accent);
				color: var(--on-accent);
				border-color: var(--accent);
			}

			/* Ховер */
			&:hover:not(.active) {
				background: var(--bg-secondary);
				color: var(--text-primary);
			}
		}
	}
}

@media (max-width: $mobile) {
	.cron-string {
		font-size: 1.5rem;
		gap: 0.5rem;
	}

	.quick-options {
		flex-wrap: wrap;
	}
}
</style>
