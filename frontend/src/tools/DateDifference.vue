<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📅 Date Difference Calculator</h1>
			<p>Calculate the exact difference between two dates</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<div class="dates-grid">
					<div class="date-input">
						<label for="startDate">Start Date</label>
						<input
							type="date"
							id="startDate"
							v-model="startDate"
							@change="calculate"
						/>
						<div class="quick-set">
							<button @click="setStartToday">Today</button>
							<button @click="setStartYesterday">Yesterday</button>
						</div>
					</div>

					<div class="swap-button">
						<button @click="swapDates" class="btn-swap" title="Swap dates">
							⇄
						</button>
					</div>

					<div class="date-input">
						<label for="endDate">End Date</label>
						<input
							type="date"
							id="endDate"
							v-model="endDate"
							@change="calculate"
						/>
						<div class="quick-set">
							<button @click="setEndToday">Today</button>
							<button @click="setEndTomorrow">Tomorrow</button>
						</div>
					</div>
				</div>

				<div class="include-options">
					<label class="checkbox-label">
						<input
							type="checkbox"
							v-model="includeEndDate"
							@change="calculate"
						/>
						Include end date in calculation
					</label>
				</div>
			</div>

			<div v-if="result" class="results-section">
				<h3>📊 Results</h3>

				<div class="main-result">
					<div class="result-number">{{ result.totalDays }}</div>
					<div class="result-label">
						{{ result.totalDays === 1 ? 'Day' : 'Days' }}
					</div>
				</div>

				<div class="breakdown-grid">
					<div class="breakdown-card">
						<div class="breakdown-icon">📆</div>
						<div class="breakdown-content">
							<div class="breakdown-value">{{ result.years }}</div>
							<div class="breakdown-label">Years</div>
						</div>
					</div>

					<div class="breakdown-card">
						<div class="breakdown-icon">📅</div>
						<div class="breakdown-content">
							<div class="breakdown-value">{{ result.months }}</div>
							<div class="breakdown-label">Months</div>
						</div>
					</div>

					<div class="breakdown-card">
						<div class="breakdown-icon">📆</div>
						<div class="breakdown-content">
							<div class="breakdown-value">{{ result.weeks }}</div>
							<div class="breakdown-label">Weeks</div>
						</div>
					</div>

					<div class="breakdown-card">
						<div class="breakdown-icon">🌅</div>
						<div class="breakdown-content">
							<div class="breakdown-value">{{ result.days }}</div>
							<div class="breakdown-label">Days</div>
						</div>
					</div>
				</div>

				<div class="detailed-breakdown">
					<h4>Detailed Breakdown</h4>
					<div class="detail-row">
						<span>Exact duration:</span>
						<strong>{{ result.exactDuration }}</strong>
					</div>
					<div class="detail-row">
						<span>Total weeks:</span>
						<strong
							>{{ result.totalWeeks }} weeks and
							{{ result.remainingDays }} days</strong
						>
					</div>
					<div class="detail-row">
						<span>Total hours:</span>
						<strong>{{ result.totalHours.toLocaleString() }} hours</strong>
					</div>
					<div class="detail-row">
						<span>Total minutes:</span>
						<strong>{{ result.totalMinutes.toLocaleString() }} minutes</strong>
					</div>
					<div class="detail-row">
						<span>Total seconds:</span>
						<strong>{{ result.totalSeconds.toLocaleString() }} seconds</strong>
					</div>
				</div>

				<div class="fun-facts" v-if="result.totalDays >= 1">
					<h4>🎉 Fun Facts</h4>
					<ul>
						<li v-if="result.totalDays >= 365">
							That's approximately
							{{ Math.floor(result.totalDays / 365) }} birthday{{
								Math.floor(result.totalDays / 365) > 1 ? 's' : ''
							}}!
						</li>
						<li>{{ result.totalDays }} sunrises and sunsets</li>
						<li v-if="result.totalDays >= 7">
							{{ result.totalWeeks }} weekends
						</li>
						<li>Approximately {{ Math.floor(result.totalDays * 3) }} meals</li>
					</ul>
				</div>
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
import { onMounted, ref } from 'vue'

const startDate = ref('')
const endDate = ref('')
const includeEndDate = ref(false)
const result = ref(null)

function calculate() {
	if (!startDate.value || !endDate.value) {
		result.value = null
		return
	}

	const start = new Date(startDate.value)
	const end = new Date(endDate.value)

	// Ensure start is before end
	const [earlier, later] = start <= end ? [start, end] : [end, start]

	// Calculate difference in milliseconds
	let diffMs = later - earlier

	// Include end date if selected
	if (includeEndDate.value) {
		diffMs += 24 * 60 * 60 * 1000
	}

	const totalDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
	const totalWeeks = Math.floor(totalDays / 7)
	const remainingDays = totalDays % 7
	const totalHours = totalDays * 24
	const totalMinutes = totalHours * 60
	const totalSeconds = totalMinutes * 60

	// Calculate years, months, days
	let years = later.getFullYear() - earlier.getFullYear()
	let months = later.getMonth() - earlier.getMonth()
	let days = later.getDate() - earlier.getDate()

	if (days < 0) {
		months--
		const prevMonth = new Date(later.getFullYear(), later.getMonth(), 0)
		days += prevMonth.getDate()
	}

	if (months < 0) {
		years--
		months += 12
	}

	// Include end date adjustment
	if (includeEndDate.value && totalDays > 0) {
		days++
		if (days >= 30) {
			days = 0
			months++
		}
		if (months >= 12) {
			months = 0
			years++
		}
	}

	// Build exact duration string
	const parts = []
	if (years > 0) parts.push(`${years} year${years > 1 ? 's' : ''}`)
	if (months > 0) parts.push(`${months} month${months > 1 ? 's' : ''}`)
	if (days > 0 || parts.length === 0)
		parts.push(`${days} day${days !== 1 ? 's' : ''}`)

	result.value = {
		totalDays,
		totalWeeks,
		remainingDays,
		totalHours,
		totalMinutes,
		totalSeconds,
		years,
		months,
		weeks: totalWeeks,
		days,
		exactDuration: parts.join(', '),
	}
}

function setStartToday() {
	startDate.value = new Date().toISOString().split('T')[0]
	calculate()
}

function setStartYesterday() {
	const yesterday = new Date()
	yesterday.setDate(yesterday.getDate() - 1)
	startDate.value = yesterday.toISOString().split('T')[0]
	calculate()
}

function setEndToday() {
	endDate.value = new Date().toISOString().split('T')[0]
	calculate()
}

function setEndTomorrow() {
	const tomorrow = new Date()
	tomorrow.setDate(tomorrow.getDate() + 1)
	endDate.value = tomorrow.toISOString().split('T')[0]
	calculate()
}

function swapDates() {
	const temp = startDate.value
	startDate.value = endDate.value
	endDate.value = temp
	calculate()
}

onMounted(() => {
	// Set default dates: today and 30 days from now
	const today = new Date()
	const future = new Date()
	future.setDate(future.getDate() + 30)

	startDate.value = today.toISOString().split('T')[0]
	endDate.value = future.toISOString().split('T')[0]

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

.input-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.dates-grid {
	display: grid;
	grid-template-columns: 1fr auto 1fr;
	gap: 1rem;
	align-items: start;
	margin-bottom: 1rem;

	@media (max-width: $mobile) {
		grid-template-columns: 1fr;

		.swap-button {
			justify-self: center;
		}
	}
}

.date-input {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input {
		width: 100%;
		margin-bottom: 0.5rem;
	}

	.quick-set {
		display: flex;
		gap: 0.5rem;

		button {
			flex: 1;
			padding: 0.375rem 0.75rem;
			font-size: 0.75rem;
			background: var(--bg-tertiary);
			color: var(--text-secondary);
			border: 1px solid var(--border);
			border-radius: var(--radius-sm);
			cursor: pointer;

			&:hover {
				border-color: var(--accent);
				color: var(--accent);
			}
		}
	}
}

.swap-button {
	align-self: center;
	padding-top: 1.5rem;
}

.btn-swap {
	width: 40px;
	height: 40px;
	padding: 0;
	font-size: 1.25rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	border-radius: 50%;
	color: var(--text-secondary);

	&:hover {
		border-color: var(--accent);
		background: var(--accent-light);
		transform: none;
		box-shadow: none;
	}
}

.include-options {
	padding-top: 0.5rem;
	border-top: 1px solid var(--border);
}

.checkbox-label {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	font-size: 0.875rem;
	cursor: pointer;

	input {
		width: auto;
	}
}

.results-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.main-result {
	text-align: center;
	padding: 2rem;
	background: linear-gradient(135deg, var(--accent-light), var(--bg-tertiary));
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;

	.result-number {
		font-size: 4rem;
		font-weight: 700;
		color: var(--accent);
		line-height: 1;
	}

	.result-label {
		font-size: 1.25rem;
		color: var(--text-secondary);
		margin-top: 0.5rem;
	}
}

.breakdown-grid {
	display: grid;
	grid-template-columns: repeat(4, 1fr);
	gap: 1rem;
	margin-bottom: 1.5rem;

	@media (max-width: $mobile) {
		grid-template-columns: repeat(2, 1fr);
	}
}

.breakdown-card {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);

	.breakdown-icon {
		font-size: 1.5rem;
	}

	.breakdown-value {
		font-size: 1.5rem;
		font-weight: 700;
		color: var(--text-primary);
	}

	.breakdown-label {
		font-size: 0.8125rem;
		color: var(--text-secondary);
	}
}

.detailed-breakdown {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	margin-bottom: 1.5rem;

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
		padding-bottom: 0.75rem;
		border-bottom: 1px solid var(--border);
	}

	.detail-row {
		display: flex;
		justify-content: space-between;
		padding: 0.5rem 0;
		font-size: 0.875rem;

		span {
			color: var(--text-secondary);
		}

		strong {
			color: var(--text-primary);
		}
	}
}

.fun-facts {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	ul {
		margin: 0;
		padding-left: 1.5rem;

		li {
			font-size: 0.875rem;
			margin: 0.25rem 0;
		}
	}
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
