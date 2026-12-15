<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>⏰ Unix Timestamp Converter</h1>
			<p>Convert between Unix timestamp and human-readable date</p>
		</header>

		<div class="tool-content">
			<div class="current-time">
				<div class="current-label">Current Unix Timestamp</div>
				<div class="current-value">{{ currentTimestamp }}</div>
				<div class="current-date">{{ currentDateTime }}</div>
				<button @click="copyCurrent" class="btn-copy-current">
					{{ copiedCurrent ? '✓ Copied' : '📋 Copy' }}
				</button>
			</div>

			<div class="converter-section">
				<h3>🔄 Timestamp to Date</h3>
				<div class="converter-grid">
					<div class="input-group">
						<label for="timestamp">Unix Timestamp</label>
						<input
							id="timestamp"
							type="text"
							v-model="timestamp"
							@input="convertTimestampToDate"
							placeholder="1704067200"
						/>
						<div class="input-hint">
							<button @click="useNow" class="btn-hint">Use Current</button>
							<span>• Supports seconds and milliseconds</span>
						</div>
					</div>

					<div class="result-group">
						<label>Result</label>
						<div class="result-box">
							<div class="result-item">
								<span class="result-label">Local:</span>
								<span class="result-value">{{ localDateTime }}</span>
							</div>
							<div class="result-item">
								<span class="result-label">UTC:</span>
								<span class="result-value">{{ utcDateTime }}</span>
							</div>
							<div class="result-item">
								<span class="result-label">ISO 8601:</span>
								<span class="result-value">{{ isoDateTime }}</span>
							</div>
							<div class="result-item">
								<span class="result-label">Relative:</span>
								<span class="result-value">{{ relativeTime }}</span>
							</div>
						</div>
					</div>
				</div>
			</div>

			<div class="converter-section">
				<h3>🔄 Date to Timestamp</h3>
				<div class="converter-grid">
					<div class="input-group">
						<label for="datetime">Date & Time</label>
						<input
							id="datetime"
							type="datetime-local"
							v-model="dateTime"
							@input="convertDateToTimestamp"
						/>
						<div class="input-hint">
							<span>Local timezone: {{ timezone }}</span>
						</div>
					</div>

					<div class="result-group">
						<label>Result</label>
						<div class="result-box">
							<div class="result-item">
								<span class="result-label">Seconds:</span>
								<span class="result-value monospace">{{
									timestampSeconds
								}}</span>
								<button
									@click="copyValue(timestampSeconds)"
									class="btn-copy-inline"
								>
									{{ copiedValue === timestampSeconds ? '✓' : '📋' }}
								</button>
							</div>
							<div class="result-item">
								<span class="result-label">Milliseconds:</span>
								<span class="result-value monospace">{{
									timestampMilliseconds
								}}</span>
								<button
									@click="copyValue(timestampMilliseconds)"
									class="btn-copy-inline"
								>
									{{ copiedValue === timestampMilliseconds ? '✓' : '📋' }}
								</button>
							</div>
						</div>
					</div>
				</div>
			</div>

			<div v-if="copiedCurrent || copiedValue" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 About Unix Timestamps</h3>
				<p>
					Unix timestamp is the number of seconds that have elapsed since
					January 1, 1970 00:00:00 UTC (the Unix epoch).
				</p>
				<p>
					<strong>Formats:</strong>
				</p>
				<ul>
					<li><strong>Seconds:</strong> 1704067200 (10 digits)</li>
					<li><strong>Milliseconds:</strong> 1704067200000 (13 digits)</li>
				</ul>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All conversions happen in your browser. No data is sent to any
					server.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, onUnmounted, ref } from 'vue'

const currentTimestamp = ref(0)
const currentDateTime = ref('')
const timestamp = ref('')
const localDateTime = ref('')
const utcDateTime = ref('')
const isoDateTime = ref('')
const relativeTime = ref('')
const dateTime = ref('')
const timestampSeconds = ref('')
const timestampMilliseconds = ref('')
const timezone = ref('')
const copiedCurrent = ref(false)
const copiedValue = ref(null)

let interval = null

function updateCurrentTime() {
	const now = Date.now()
	currentTimestamp.value = Math.floor(now / 1000)
	currentDateTime.value = new Date(now).toLocaleString('en-US', {
		dateStyle: 'full',
		timeStyle: 'long',
	})
}

function convertTimestampToDate() {
	if (!timestamp.value) {
		clearResults()
		return
	}

	let ts = parseInt(timestamp.value)

	// Detect if it's in milliseconds
	if (ts > 10000000000) {
		// It's in milliseconds
	} else {
		// Convert to milliseconds
		ts = ts * 1000
	}

	const date = new Date(ts)

	if (isNaN(date.getTime())) {
		clearResults()
		return
	}

	localDateTime.value = date.toLocaleString('en-US', {
		dateStyle: 'full',
		timeStyle: 'long',
	})

	utcDateTime.value = date.toUTCString()
	isoDateTime.value = date.toISOString()
	relativeTime.value = getRelativeTime(date)
}

function convertDateToTimestamp() {
	if (!dateTime.value) {
		timestampSeconds.value = ''
		timestampMilliseconds.value = ''
		return
	}

	const date = new Date(dateTime.value)
	const ts = date.getTime()

	timestampSeconds.value = Math.floor(ts / 1000).toString()
	timestampMilliseconds.value = ts.toString()
}

function clearResults() {
	localDateTime.value = ''
	utcDateTime.value = ''
	isoDateTime.value = ''
	relativeTime.value = ''
}

function useNow() {
	timestamp.value = currentTimestamp.value.toString()
	convertTimestampToDate()
}

async function copyCurrent() {
	try {
		await navigator.clipboard.writeText(currentTimestamp.value.toString())
		copiedCurrent.value = true
		setTimeout(() => (copiedCurrent.value = false), 2000)
	} catch {}
}

async function copyValue(value) {
	try {
		await navigator.clipboard.writeText(value)
		copiedValue.value = value
		setTimeout(() => (copiedValue.value = null), 2000)
	} catch {}
}

function getRelativeTime(date) {
	const now = new Date()
	const diff = now - date
	const seconds = Math.floor(diff / 1000)
	const minutes = Math.floor(seconds / 60)
	const hours = Math.floor(minutes / 60)
	const days = Math.floor(hours / 24)

	if (seconds < 60) return `${seconds} second${seconds !== 1 ? 's' : ''} ago`
	if (minutes < 60) return `${minutes} minute${minutes !== 1 ? 's' : ''} ago`
	if (hours < 24) return `${hours} hour${hours !== 1 ? 's' : ''} ago`
	if (days < 30) return `${days} day${days !== 1 ? 's' : ''} ago`

	return date.toLocaleDateString()
}

onMounted(() => {
	updateCurrentTime()
	interval = setInterval(updateCurrentTime, 1000)

	// Get timezone
	timezone.value = Intl.DateTimeFormat().resolvedOptions().timeZone

	// Set current datetime
	const now = new Date()
	const offset = now.getTimezoneOffset() * 60000
	const localISOTime = new Date(now - offset).toISOString().slice(0, 16)
	dateTime.value = localISOTime
	convertDateToTimestamp()
})

onUnmounted(() => {
	if (interval) clearInterval(interval)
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

.current-time {
	position: relative;
	padding: 2rem;
	text-align: center;
	background: linear-gradient(135deg, var(--accent-light), var(--bg-tertiary));
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	.current-label {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--text-secondary);
		margin-bottom: 0.5rem;
	}

	.current-value {
		font-size: 2.5rem;
		font-weight: 700;
		font-family: 'JetBrains Mono', monospace;
		color: var(--accent);
		margin-bottom: 0.5rem;
	}

	.current-date {
		font-size: 0.9375rem;
		color: var(--text-secondary);
	}

	.btn-copy-current {
		position: absolute;
		top: 1rem;
		right: 1rem;
		padding: 0.5rem 1rem;
		font-size: 0.875rem;
	}
}

.converter-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.converter-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1.5rem;

	@media (max-width: $tablet) {
		grid-template-columns: 1fr;
	}
}

.input-group {
	label {
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}
}

.input-hint {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	margin-top: 0.5rem;
	font-size: 0.8125rem;
	color: var(--text-tertiary);
}

.btn-hint {
	padding: 0.25rem 0.75rem;
	font-size: 0.8125rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	color: var(--text-secondary);

	&:hover {
		background: var(--bg-primary);
		transform: none;
		box-shadow: none;
	}
}

.result-group {
	label {
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}
}

.result-box {
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
}

.result-item {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 0.75rem;

	.result-label {
		font-size: 0.8125rem;
		font-weight: 500;
		color: var(--text-secondary);
		min-width: 100px;
	}

	.result-value {
		flex: 1;
		font-size: 0.875rem;
		color: var(--text-primary);
		word-break: break-word;

		&.monospace {
			font-family: 'JetBrains Mono', monospace;
		}
	}
}

.btn-copy-inline {
	flex-shrink: 0;
	padding: 0.25rem 0.5rem;
	font-size: 0.75rem;
	background: transparent;
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-secondary);
		transform: none;
		box-shadow: none;
	}
}

.info-box {
	margin-top: 2rem;
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	p {
		font-size: 0.875rem;
		line-height: 1.6;
		margin-bottom: 0.75rem;

		&:last-child {
			margin-bottom: 0;
		}
	}

	ul {
		margin: 0.5rem 0 0 1.25rem;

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
	margin-top: 2rem;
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
