<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🎮 Discord Timestamp Generator</h1>
			<p>Generate dynamic timestamps for Discord messages</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<h3>📅 Select Date & Time</h3>

				<div class="datetime-inputs">
					<div class="input-group">
						<label for="date">Date</label>
						<input
							type="date"
							id="date"
							v-model="selectedDate"
							@change="updateTimestamp"
						/>
					</div>

					<div class="input-group">
						<label for="time">Time</label>
						<input
							type="time"
							id="time"
							v-model="selectedTime"
							@change="updateTimestamp"
						/>
					</div>

					<div class="input-group">
						<label for="timezone">Timezone</label>
						<select
							id="timezone"
							v-model="selectedTimezone"
							@change="updateTimestamp"
						>
							<option value="local">Local ({{ localTimezone }})</option>
							<option value="UTC">UTC</option>
							<option value="America/New_York">Eastern Time (ET)</option>
							<option value="America/Los_Angeles">Pacific Time (PT)</option>
							<option value="Europe/London">London (GMT/BST)</option>
							<option value="Europe/Paris">Central European (CET)</option>
							<option value="Europe/Moscow">Moscow (MSK)</option>
							<option value="Asia/Tokyo">Tokyo (JST)</option>
							<option value="Asia/Shanghai">China (CST)</option>
						</select>
					</div>
				</div>

				<div class="quick-buttons">
					<button @click="setNow" class="btn-quick">Now</button>
					<button @click="addTime(1, 'hour')" class="btn-quick">+1 Hour</button>
					<button @click="addTime(1, 'day')" class="btn-quick">+1 Day</button>
					<button @click="addTime(7, 'day')" class="btn-quick">+1 Week</button>
					<button @click="addTime(1, 'month')" class="btn-quick">
						+1 Month
					</button>
				</div>
			</div>

			<div class="timestamp-section">
				<div class="unix-display">
					<span class="unix-label">Unix Timestamp:</span>
					<span class="unix-value">{{ unixTimestamp }}</span>
					<button
						@click="copyValue(unixTimestamp.toString())"
						class="btn-copy-small"
					>
						{{ copiedValue === unixTimestamp.toString() ? '✓' : '📋' }}
					</button>
				</div>
			</div>

			<div class="formats-section">
				<h3>📝 Discord Timestamp Formats</h3>

				<div class="formats-grid">
					<div v-for="format in formats" :key="format.code" class="format-card">
						<div class="format-header">
							<span class="format-name">{{ format.name }}</span>
							<span class="format-style">{{ format.style }}</span>
						</div>

						<div class="format-preview">
							{{ format.preview }}
						</div>

						<div class="format-code">
							<code>{{ format.discord }}</code>
							<button @click="copyValue(format.discord)" class="btn-copy">
								{{ copiedValue === format.discord ? '✓ Copied' : '📋 Copy' }}
							</button>
						</div>
					</div>
				</div>
			</div>

			<div class="preview-section">
				<h3>👀 How it looks in Discord</h3>
				<div class="discord-preview">
					<div class="discord-message">
						<div class="discord-avatar">🤖</div>
						<div class="discord-content">
							<div class="discord-username">AdsFreeTools Bot</div>
							<div class="discord-text">
								The event starts
								<span class="discord-timestamp">{{ formats[5]?.preview }}</span>
								<br />
								That's
								<span class="discord-timestamp">{{ formats[0]?.preview }}</span>
							</div>
						</div>
					</div>
				</div>
			</div>

			<div v-if="copiedValue" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 How Discord Timestamps Work</h3>
				<p>
					Discord timestamps automatically adjust to each user's local timezone.
					When you paste <code>&lt;t:1234567890:R&gt;</code> in Discord, every
					user will see the time converted to their own timezone.
				</p>
				<p><strong>Format codes:</strong></p>
				<ul>
					<li><code>t</code> — Short time (9:30 PM)</li>
					<li><code>T</code> — Long time (9:30:00 PM)</li>
					<li><code>d</code> — Short date (01/30/2024)</li>
					<li><code>D</code> — Long date (January 30, 2024)</li>
					<li><code>f</code> — Short date/time (default)</li>
					<li><code>F</code> — Long date/time</li>
					<li><code>R</code> — Relative (in 2 hours, 3 days ago)</li>
				</ul>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All timestamps are generated locally in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, onMounted, ref } from 'vue'

const selectedDate = ref('')
const selectedTime = ref('')
const selectedTimezone = ref('local')
const copiedValue = ref(null)

const localTimezone = Intl.DateTimeFormat().resolvedOptions().timeZone

const unixTimestamp = ref(Math.floor(Date.now() / 1000))

const formats = computed(() => {
	const ts = unixTimestamp.value
	const date = new Date(ts * 1000)

	return [
		{
			code: 'R',
			name: 'Relative',
			style: 'Dynamic',
			discord: `<t:${ts}:R>`,
			preview: getRelativeTime(date),
		},
		{
			code: 't',
			name: 'Short Time',
			style: '9:30 PM',
			discord: `<t:${ts}:t>`,
			preview: date.toLocaleTimeString('en-US', {
				hour: 'numeric',
				minute: '2-digit',
			}),
		},
		{
			code: 'T',
			name: 'Long Time',
			style: '9:30:00 PM',
			discord: `<t:${ts}:T>`,
			preview: date.toLocaleTimeString('en-US', {
				hour: 'numeric',
				minute: '2-digit',
				second: '2-digit',
			}),
		},
		{
			code: 'd',
			name: 'Short Date',
			style: '01/30/2024',
			discord: `<t:${ts}:d>`,
			preview: date.toLocaleDateString('en-US'),
		},
		{
			code: 'D',
			name: 'Long Date',
			style: 'January 30, 2024',
			discord: `<t:${ts}:D>`,
			preview: date.toLocaleDateString('en-US', {
				month: 'long',
				day: 'numeric',
				year: 'numeric',
			}),
		},
		{
			code: 'f',
			name: 'Short Date/Time',
			style: 'Default',
			discord: `<t:${ts}:f>`,
			preview: date.toLocaleDateString('en-US', {
				month: 'long',
				day: 'numeric',
				year: 'numeric',
				hour: 'numeric',
				minute: '2-digit',
			}),
		},
		{
			code: 'F',
			name: 'Long Date/Time',
			style: 'Full',
			discord: `<t:${ts}:F>`,
			preview: date.toLocaleDateString('en-US', {
				weekday: 'long',
				month: 'long',
				day: 'numeric',
				year: 'numeric',
				hour: 'numeric',
				minute: '2-digit',
			}),
		},
	]
})

function updateTimestamp() {
	if (!selectedDate.value || !selectedTime.value) return

	const dateTimeString = `${selectedDate.value}T${selectedTime.value}`
	let date

	if (selectedTimezone.value === 'local') {
		date = new Date(dateTimeString)
	} else if (selectedTimezone.value === 'UTC') {
		date = new Date(dateTimeString + 'Z')
	} else {
		// Для других таймзон используем простой расчёт
		date = new Date(dateTimeString)
	}

	unixTimestamp.value = Math.floor(date.getTime() / 1000)
}

function setNow() {
	const now = new Date()
	selectedDate.value = now.toISOString().split('T')[0]
	selectedTime.value = now.toTimeString().slice(0, 5)
	unixTimestamp.value = Math.floor(now.getTime() / 1000)
}

function addTime(amount, unit) {
	const date = new Date(unixTimestamp.value * 1000)

	switch (unit) {
		case 'hour':
			date.setHours(date.getHours() + amount)
			break
		case 'day':
			date.setDate(date.getDate() + amount)
			break
		case 'month':
			date.setMonth(date.getMonth() + amount)
			break
	}

	selectedDate.value = date.toISOString().split('T')[0]
	selectedTime.value = date.toTimeString().slice(0, 5)
	unixTimestamp.value = Math.floor(date.getTime() / 1000)
}

function getRelativeTime(date) {
	const now = new Date()
	const diff = date - now
	const seconds = Math.floor(Math.abs(diff) / 1000)
	const minutes = Math.floor(seconds / 60)
	const hours = Math.floor(minutes / 60)
	const days = Math.floor(hours / 24)

	const isPast = diff < 0

	if (seconds < 60) {
		return isPast ? 'just now' : 'in a few seconds'
	} else if (minutes < 60) {
		return isPast
			? `${minutes} minute${minutes > 1 ? 's' : ''} ago`
			: `in ${minutes} minute${minutes > 1 ? 's' : ''}`
	} else if (hours < 24) {
		return isPast
			? `${hours} hour${hours > 1 ? 's' : ''} ago`
			: `in ${hours} hour${hours > 1 ? 's' : ''}`
	} else if (days < 30) {
		return isPast
			? `${days} day${days > 1 ? 's' : ''} ago`
			: `in ${days} day${days > 1 ? 's' : ''}`
	} else {
		return date.toLocaleDateString()
	}
}

async function copyValue(value) {
	try {
		await navigator.clipboard.writeText(value)
		copiedValue.value = value
		setTimeout(() => (copiedValue.value = null), 2000)
	} catch {
	}
}

onMounted(() => {
	setNow()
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
	margin-bottom: 1.5rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.datetime-inputs {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
	gap: 1rem;
	margin-bottom: 1.25rem;
}

.input-group {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input,
	select {
		width: 100%;
	}
}

.quick-buttons {
	display: flex;
	flex-wrap: wrap;
	gap: 0.5rem;
}

.btn-quick {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	background: var(--bg-tertiary);
	color: var(--text-primary);
	border: 1px solid var(--border);

	&:hover {
		border-color: var(--accent);
		transform: none;
		box-shadow: none;
	}
}

.timestamp-section {
	margin-bottom: 1.5rem;
}

.unix-display {
	display: flex;
	align-items: center;
	gap: 1rem;
	padding: 1rem 1.5rem;
	background: linear-gradient(135deg, var(--accent-light), var(--bg-tertiary));
	border-radius: var(--radius-md);

	.unix-label {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--text-secondary);
	}

	.unix-value {
		font-size: 1.5rem;
		font-weight: 700;
		font-family: 'JetBrains Mono', monospace;
		color: var(--accent);
	}
}

.btn-copy-small {
	padding: 0.375rem 0.75rem;
	font-size: 0.875rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-tertiary);
		transform: none;
		box-shadow: none;
	}
}

.formats-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.formats-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
	gap: 1rem;
}

.format-card {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	transition: all $transition-base;

	&:hover {
		border-color: var(--accent);
	}
}

.format-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.75rem;

	.format-name {
		font-weight: 600;
		color: var(--text-primary);
	}

	.format-style {
		font-size: 0.75rem;
		padding: 0.25rem 0.5rem;
		background: var(--bg-tertiary);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
	}
}

.format-preview {
	font-size: 1.125rem;
	color: var(--accent);
	margin-bottom: 0.75rem;
	padding: 0.5rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);
	text-align: center;
}

.format-code {
	display: flex;
	align-items: center;
	gap: 0.5rem;

	code {
		flex: 1;
		font-size: 0.8125rem;
		padding: 0.5rem;
		overflow-x: auto;
	}

	.btn-copy {
		padding: 0.375rem 0.75rem;
		font-size: 0.8125rem;
		white-space: nowrap;
	}
}

.preview-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.discord-preview {
	background: #36393f;
	border-radius: var(--radius-md);
	padding: 1rem;
}

.discord-message {
	display: flex;
	gap: 1rem;
}

.discord-avatar {
	width: 40px;
	height: 40px;
	border-radius: 50%;
	background: #5865f2;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 1.25rem;
	flex-shrink: 0;
}

.discord-content {
	flex: 1;
}

.discord-username {
	font-weight: 600;
	color: #bcc6ff;
	margin-bottom: 0.25rem;
}

.discord-text {
	color: #dcddde;
	line-height: 1.5;
}

.discord-timestamp {
	background: rgba(88, 101, 242, 0.2);
	padding: 0 0.25rem;
	border-radius: 3px;
	color: #7dd3fc;
}

.info-box {
	margin-bottom: 2rem;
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
	}

	ul {
		margin: 0.5rem 0 0 1.25rem;

		li {
			font-size: 0.875rem;
			margin: 0.25rem 0;
		}
	}

	code {
		font-size: 0.8125rem;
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
