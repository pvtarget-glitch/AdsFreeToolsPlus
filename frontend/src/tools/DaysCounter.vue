<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📆 Days Counter</h1>
			<p>Count days since a past event or days until a future event</p>
		</header>

		<div class="tool-content">
			<div class="mode-switch">
				<button @click="mode = 'since'" :class="{ active: mode === 'since' }">
					📅 Days Since
				</button>
				<button @click="mode = 'until'" :class="{ active: mode === 'until' }">
					🎯 Days Until
				</button>
			</div>

			<div class="input-section">
				<div class="date-input-group">
					<label for="targetDate">
						{{
							mode === 'since' ? 'Event Date (past)' : 'Target Date (future)'
						}}
					</label>
					<input
						type="date"
						id="targetDate"
						v-model="targetDate"
						@change="calculate"
					/>
				</div>

				<div class="event-name-group">
					<label for="eventName">Event Name (optional)</label>
					<input
						type="text"
						id="eventName"
						v-model="eventName"
						:placeholder="
							mode === 'since'
								? 'e.g., Started Learning Piano'
								: 'e.g., Summer Vacation'
						"
					/>
				</div>

				<div class="preset-events">
					<h4>Quick Presets</h4>
					<div class="presets-grid">
						<button
							v-for="preset in currentPresets"
							:key="preset.name"
							@click="applyPreset(preset)"
							class="preset-btn"
						>
							<span class="preset-icon">{{ preset.icon }}</span>
							<span class="preset-name">{{ preset.name }}</span>
						</button>
					</div>
				</div>
			</div>

			<div v-if="result" class="result-section">
				<div class="main-counter">
					<div class="counter-value" :class="mode">{{ result.days }}</div>
					<div class="counter-label">
						{{ result.days === 1 ? 'Day' : 'Days' }}
						{{ mode === 'since' ? 'Since' : 'Until' }}
					</div>
					<div v-if="eventName" class="counter-event">{{ eventName }}</div>
				</div>

				<div class="countdown-grid">
					<div class="countdown-item">
						<div class="countdown-value">{{ result.years }}</div>
						<div class="countdown-label">Years</div>
					</div>
					<div class="countdown-item">
						<div class="countdown-value">{{ result.months }}</div>
						<div class="countdown-label">Months</div>
					</div>
					<div class="countdown-item">
						<div class="countdown-value">{{ result.weeks }}</div>
						<div class="countdown-label">Weeks</div>
					</div>
					<div class="countdown-item">
						<div class="countdown-value">{{ result.remainingDays }}</div>
						<div class="countdown-label">Days</div>
					</div>
				</div>

				<div class="more-info">
					<div class="info-row">
						<span class="info-label">{{
							mode === 'since' ? 'Event Date:' : 'Target Date:'
						}}</span>
						<span class="info-value">{{ result.formattedDate }}</span>
					</div>
					<div class="info-row">
						<span class="info-label">Day of Week:</span>
						<span class="info-value">{{ result.dayOfWeek }}</span>
					</div>
					<div class="info-row">
						<span class="info-label">Total Hours:</span>
						<span class="info-value">{{ result.hours.toLocaleString() }}</span>
					</div>
					<div class="info-row">
						<span class="info-label">Total Minutes:</span>
						<span class="info-value">{{
							result.minutes.toLocaleString()
						}}</span>
					</div>
					<div class="info-row" v-if="mode === 'since'">
						<span class="info-label">Percentage of Year:</span>
						<span class="info-value">{{ result.percentOfYear }}%</span>
					</div>
				</div>

				<div v-if="result.milestone" class="milestone-alert">
					🎉 <strong>Milestone!</strong> {{ result.milestone }}
				</div>

				<div class="share-section">
					<button @click="copyShareText" class="btn btn-outline">
						{{ copied ? '✓ Copied!' : '📋 Copy Share Text' }}
					</button>
				</div>
			</div>

			<div v-if="copied" class="message success">
				✓ Share text copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All calculations happen in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, onMounted, ref, watch } from 'vue'

const mode = ref('since')
const targetDate = ref('')
const eventName = ref('')
const result = ref(null)
const copied = ref(false)

const presetsSince = [
	{ name: 'New Year 2024', date: '2024-01-01', icon: '🎆' },
	{ name: 'My Birthday', date: '', icon: '🎂', dynamic: true },
	{ name: '100 Days Ago', date: '', icon: '📅', offset: -100 },
	{ name: 'Start of Month', date: '', icon: '📆', startOfMonth: true },
]

const presetsUntil = [
	{ name: 'New Year 2025', date: '2025-01-01', icon: '🎆' },
	{ name: 'Christmas', date: '', icon: '🎄', christmas: true },
	{ name: 'In 30 Days', date: '', icon: '📅', offset: 30 },
	{ name: 'In 100 Days', date: '', icon: '🎯', offset: 100 },
]

const currentPresets = computed(() => {
	return mode.value === 'since' ? presetsSince : presetsUntil
})

function calculate() {
	if (!targetDate.value) {
		result.value = null
		return
	}

	const target = new Date(targetDate.value)
	const today = new Date()
	today.setHours(0, 0, 0, 0)
	target.setHours(0, 0, 0, 0)

	const diffMs = mode.value === 'since' ? today - target : target - today

	const days = Math.floor(diffMs / (1000 * 60 * 60 * 24))
	const hours = days * 24
	const minutes = hours * 60

	const years = Math.floor(days / 365)
	const remainingAfterYears = days % 365
	const months = Math.floor(remainingAfterYears / 30)
	const weeks = Math.floor(days / 7)
	const remainingDays = days % 7

	const percentOfYear = (((days % 365) / 365) * 100).toFixed(1)

	const formattedDate = target.toLocaleDateString('en-US', {
		weekday: 'long',
		year: 'numeric',
		month: 'long',
		day: 'numeric',
	})

	const dayOfWeek = target.toLocaleDateString('en-US', { weekday: 'long' })

	// Check for milestones
	let milestone = null
	if (days === 100) milestone = '100 days!'
	else if (days === 365) milestone = '1 year!'
	else if (days === 500) milestone = '500 days!'
	else if (days === 1000) milestone = '1000 days!'
	else if (days % 365 === 0 && days > 0) milestone = `${days / 365} years!`

	result.value = {
		days,
		years,
		months,
		weeks,
		remainingDays,
		hours,
		minutes,
		percentOfYear,
		formattedDate,
		dayOfWeek,
		milestone,
	}
}

function applyPreset(preset) {
	eventName.value = preset.name

	if (preset.date) {
		targetDate.value = preset.date
	} else if (preset.offset) {
		const date = new Date()
		date.setDate(date.getDate() + preset.offset)
		targetDate.value = date.toISOString().split('T')[0]
	} else if (preset.startOfMonth) {
		const date = new Date()
		date.setDate(1)
		targetDate.value = date.toISOString().split('T')[0]
	} else if (preset.christmas) {
		const year =
			new Date().getMonth() === 11 && new Date().getDate() > 25
				? new Date().getFullYear() + 1
				: new Date().getFullYear()
		targetDate.value = `${year}-12-25`
	} else if (preset.dynamic) {
		// User needs to set their own date
		eventName.value = preset.name
		targetDate.value = ''
		return
	}

	calculate()
}

async function copyShareText() {
	if (!result.value) return

	const text =
		mode.value === 'since'
			? `📅 ${result.value.days} days since ${eventName.value || 'this date'}! That's ${result.value.years} years, ${result.value.months} months, and ${result.value.remainingDays} days. Generated at pvtarget-glitch.github.io/AdsFreeTools`
			: `🎯 ${result.value.days} days until ${eventName.value || 'this date'}! The countdown is on! Generated at pvtarget-glitch.github.io/AdsFreeTools`

	try {
		await navigator.clipboard.writeText(text)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {}
}

watch(mode, () => {
	// Reset when mode changes
	targetDate.value = ''
	eventName.value = ''
	result.value = null
})

onMounted(() => {
	// Default: 30 days ago for "since" mode
	const date = new Date()
	date.setDate(date.getDate() - 30)
	targetDate.value = date.toISOString().split('T')[0]
	eventName.value = '30 Days Ago'
	calculate()
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
	margin: 0 auto;
}

.tool-header {
	margin-bottom: 2rem;

	h1 {
		font-size: 1.75rem;
		margin-bottom: 0.375rem;
	}

	p {
		color: var(--text-secondary);
		margin: 0;
	}
}

.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.375rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 0.375rem;

	button {
		flex: 1;
		padding: 1rem;
		font-size: 1rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-lg) - 4px);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			box-shadow: var(--shadow-md);
		}

		&:hover:not(.active) {
			color: var(--text-primary);
			background: var(--bg-tertiary);
			transform: none;
			box-shadow: none;
		}
	}
}

.input-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.date-input-group,
.event-name-group {
	margin-bottom: 1.25rem;

	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input {
		width: 100%;
	}
}

.preset-events {
	padding-top: 1rem;
	border-top: 1px solid var(--border);

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.presets-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
	gap: 0.75rem;
}

.preset-btn {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	padding: 0.75rem 1rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	cursor: pointer;
	transition: all $transition-fast;

	&:hover {
		border-color: var(--accent);
		transform: none;
		box-shadow: none;
	}

	.preset-icon {
		font-size: 1.25rem;
	}

	.preset-name {
		font-size: 0.8125rem;
		color: var(--text-primary);
	}
}

.result-section {
	margin-bottom: 2rem;
}

.main-counter {
	text-align: center;
	padding: 3rem 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;

	.counter-value {
		font-size: 5rem;
		font-weight: 700;
		line-height: 1;

		&.since {
			color: var(--accent);
		}

		&.until {
			color: #f59e0b;
		}
	}

	.counter-label {
		font-size: 1.25rem;
		color: var(--text-secondary);
		margin-top: 0.5rem;
	}

	.counter-event {
		font-size: 1.125rem;
		color: var(--text-primary);
		font-weight: 500;
		margin-top: 0.75rem;
	}
}

.countdown-grid {
	display: grid;
	grid-template-columns: repeat(4, 1fr);
	gap: 1rem;
	margin-bottom: 1.5rem;

	@media (max-width: $mobile) {
		grid-template-columns: repeat(2, 1fr);
	}
}

.countdown-item {
	text-align: center;
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);

	.countdown-value {
		font-size: 2rem;
		font-weight: 700;
		color: var(--text-primary);
		line-height: 1;
	}

	.countdown-label {
		font-size: 0.8125rem;
		color: var(--text-secondary);
		margin-top: 0.375rem;
	}
}

.more-info {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	margin-bottom: 1rem;
}

.info-row {
	display: flex;
	justify-content: space-between;
	padding: 0.5rem 0;
	font-size: 0.875rem;
	border-bottom: 1px solid var(--border);

	&:last-child {
		border-bottom: none;
	}

	.info-label {
		color: var(--text-secondary);
	}

	.info-value {
		font-weight: 500;
		color: var(--text-primary);
	}
}

.milestone-alert {
	padding: 1rem 1.25rem;
	background: rgba(59, 130, 246, 0.1);
	border: 1px solid var(--accent);
	border-radius: var(--radius-md);
	font-size: 1rem;
	text-align: center;
	margin-bottom: 1rem;
}

.share-section {
	text-align: center;
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.icon {
		flex-shrink: 0;
	}
}
</style>
