<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔍 Regex Tester</h1>
			<p>Test and debug regular expressions in real-time</p>
		</header>

		<div class="tool-content">
			<div class="regex-input-section">
				<label for="regex">Regular Expression</label>
				<div class="regex-input-wrapper">
					<span class="regex-delimiter">/</span>
					<input
						type="text"
						id="regex"
						v-model="pattern"
						placeholder="Enter regex pattern..."
						@input="test"
					/>
					<span class="regex-delimiter">/</span>
					<input
						type="text"
						v-model="flags"
						placeholder="gi"
						class="flags-input"
						@input="test"
					/>
				</div>

				<div v-if="error" class="regex-error">⚠️ {{ error }}</div>
			</div>

			<div class="flags-section">
				<label>Flags:</label>
				<div class="flag-buttons">
					<button
						@click="toggleFlag('g')"
						:class="{ active: flags.includes('g') }"
						title="Global - find all matches"
					>
						g
					</button>
					<button
						@click="toggleFlag('i')"
						:class="{ active: flags.includes('i') }"
						title="Case insensitive"
					>
						i
					</button>
					<button
						@click="toggleFlag('m')"
						:class="{ active: flags.includes('m') }"
						title="Multiline"
					>
						m
					</button>
					<button
						@click="toggleFlag('s')"
						:class="{ active: flags.includes('s') }"
						title="Dotall - dot matches newlines"
					>
						s
					</button>
				</div>
			</div>

			<div class="test-string-section">
				<label for="testString">Test String</label>
				<textarea
					id="testString"
					v-model="testString"
					placeholder="Enter text to test against..."
					@input="test"
					spellcheck="false"
				></textarea>
			</div>

			<div class="results-section">
				<div class="results-header">
					<h3>Results</h3>
					<span v-if="matches.length > 0" class="match-count">
						{{ matches.length }} match{{ matches.length !== 1 ? 'es' : '' }}
					</span>
				</div>

				<div class="highlighted-text" v-html="highlightedText"></div>

				<div v-if="matches.length > 0" class="matches-list">
					<h4>Match Details</h4>
					<div
						v-for="(match, index) in matches"
						:key="index"
						class="match-item"
					>
						<span class="match-index">#{{ index + 1 }}</span>
						<code class="match-value">{{ match.value }}</code>
						<span class="match-position">Position: {{ match.index }}</span>
						<span v-if="match.groups" class="match-groups">
							Groups: {{ JSON.stringify(match.groups) }}
						</span>
					</div>
				</div>

				<div v-else-if="pattern && testString && !error" class="no-matches">
					No matches found
				</div>
			</div>

			<div class="presets-section">
				<h3>📚 Common Patterns</h3>
				<div class="presets-grid">
					<button
						v-for="preset in presets"
						:key="preset.name"
						@click="applyPreset(preset)"
						class="preset-btn"
					>
						<span class="preset-name">{{ preset.name }}</span>
						<code class="preset-pattern">{{ preset.pattern }}</code>
					</button>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All regex testing happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const pattern = ref('')
const flags = ref('g')
const testString = ref('')
const error = ref('')
const matches = ref([])

const presets = [
	{ name: 'Email', pattern: '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}' },
	{ name: 'URL', pattern: "https?:\\/\\/[\\w\\-._~:/?#[\\]@!$&'()*+,;=%]+" },
	{ name: 'Phone (US)', pattern: '\\(?\\d{3}\\)?[-\\s.]?\\d{3}[-\\s.]?\\d{4}' },
	{ name: 'IP Address', pattern: '\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b' },
	{ name: 'Date (YYYY-MM-DD)', pattern: '\\d{4}-\\d{2}-\\d{2}' },
	{ name: 'Time (HH:MM)', pattern: '\\d{1,2}:\\d{2}(?::\\d{2})?' },
	{ name: 'Hex Color', pattern: '#?([a-fA-F0-9]{6}|[a-fA-F0-9]{3})' },
	{ name: 'HTML Tag', pattern: '<[^>]+>' },
	{ name: 'Numbers Only', pattern: '\\d+' },
	{ name: 'Words Only', pattern: '\\b[a-zA-Z]+\\b' },
	{ name: 'Username', pattern: '[a-zA-Z0-9_]{3,16}' },
	{
		name: 'Password (Strong)',
		pattern: '(?=.*[a-z])(?=.*[A-Z])(?=.*\\d).{8,}',
	},
]

const highlightedText = computed(() => {
	if (!pattern.value || !testString.value || error.value) {
		return escapeHtml(testString.value)
	}

	try {
		const regex = new RegExp(pattern.value, flags.value)
		const text = testString.value

		if (!flags.value.includes('g')) {
			const match = text.match(regex)
			if (match) {
				const index = match.index
				const before = escapeHtml(text.slice(0, index))
				const matched = escapeHtml(match[0])
				const after = escapeHtml(text.slice(index + match[0].length))
				return `${before}<mark class="highlight">${matched}</mark>${after}`
			}
			return escapeHtml(text)
		}

		// Global flag
		let result = ''
		let lastIndex = 0
		let match

		const globalRegex = new RegExp(pattern.value, flags.value)

		while ((match = globalRegex.exec(text)) !== null) {
			result += escapeHtml(text.slice(lastIndex, match.index))
			result += `<mark class="highlight">${escapeHtml(match[0])}</mark>`
			lastIndex = globalRegex.lastIndex

			// Prevent infinite loop for zero-length matches
			if (match[0].length === 0) {
				globalRegex.lastIndex++
			}
		}

		result += escapeHtml(text.slice(lastIndex))
		return result
	} catch (e) {
		return escapeHtml(testString.value)
	}
})

function test() {
	error.value = ''
	matches.value = []

	if (!pattern.value || !testString.value) return

	try {
		const regex = new RegExp(pattern.value, flags.value)

		if (flags.value.includes('g')) {
			let match
			while ((match = regex.exec(testString.value)) !== null) {
				matches.value.push({
					value: match[0],
					index: match.index,
					groups: match.groups || null,
				})

				// Prevent infinite loop
				if (match[0].length === 0) {
					regex.lastIndex++
				}
			}
		} else {
			const match = testString.value.match(regex)
			if (match) {
				matches.value.push({
					value: match[0],
					index: match.index,
					groups: match.groups || null,
				})
			}
		}
	} catch (e) {
		error.value = e.message
	}
}

function toggleFlag(flag) {
	if (flags.value.includes(flag)) {
		flags.value = flags.value.replace(flag, '')
	} else {
		flags.value += flag
	}
	test()
}

function applyPreset(preset) {
	pattern.value = preset.pattern
	test()
}

function escapeHtml(text) {
	const div = document.createElement('div')
	div.textContent = text
	return div.innerHTML
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1000px;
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

.regex-input-section {
	margin-bottom: 1rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}
}

.regex-input-wrapper {
	display: flex;
	align-items: center;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	overflow: hidden;

	.regex-delimiter {
		padding: 0 0.75rem;
		font-size: 1.25rem;
		font-family: 'JetBrains Mono', monospace;
		color: var(--text-tertiary);
		background: var(--bg-tertiary);
	}

	input {
		flex: 1;
		border: none;
		background: transparent;
		font-family: 'JetBrains Mono', monospace;

		&:focus {
			box-shadow: none;
		}
	}

	.flags-input {
		width: 60px;
		text-align: center;
	}
}

.regex-error {
	margin-top: 0.5rem;
	padding: 0.5rem 0.75rem;
	background: rgba(239, 68, 68, 0.1);
	border-radius: var(--radius-sm);
	color: var(--error);
	font-size: 0.875rem;
}

.flags-section {
	display: flex;
	align-items: center;
	gap: 1rem;
	margin-bottom: 1.5rem;

	label {
		font-size: 0.875rem;
		font-weight: 500;
	}
}

.flag-buttons {
	display: flex;
	gap: 0.5rem;

	button {
		width: 36px;
		height: 36px;
		padding: 0;
		font-family: 'JetBrains Mono', monospace;
		font-weight: 600;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		color: var(--text-secondary);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}

		&:hover:not(.active) {
			border-color: var(--accent);
			transform: none;
			box-shadow: none;
		}
	}
}

.test-string-section {
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 150px;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.9375rem;
		line-height: 1.6;
	}
}

.results-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.results-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;

	h3 {
		font-size: 1rem;
		margin: 0;
	}

	.match-count {
		padding: 0.25rem 0.75rem;
		background: var(--accent-light);
		color: var(--accent);
		border-radius: var(--radius-sm);
		font-size: 0.875rem;
		font-weight: 500;
	}
}

.highlighted-text {
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	font-family: 'JetBrains Mono', monospace;
	font-size: 0.875rem;
	line-height: 1.6;
	white-space: pre-wrap;
	word-break: break-word;
	min-height: 60px;
	max-height: 200px;
	overflow-y: auto;

	:deep(.highlight) {
		background: var(--accent-light);
		color: var(--accent-hover);
		padding: 0.125rem 0.25rem;
		border-radius: 2px;
	}
}

.matches-list {
	margin-top: 1.5rem;

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}
}

.match-item {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 0.75rem;
	padding: 0.75rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);
	margin-bottom: 0.5rem;
	font-size: 0.875rem;

	.match-index {
		font-weight: 600;
		color: var(--accent);
	}

	.match-value {
		padding: 0.25rem 0.5rem;
		background: var(--bg-secondary);
		border-radius: var(--radius-sm);
	}

	.match-position {
		color: var(--text-secondary);
	}

	.match-groups {
		color: var(--text-tertiary);
		font-size: 0.8125rem;
	}
}

.no-matches {
	text-align: center;
	padding: 2rem;
	color: var(--text-tertiary);
}

.presets-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.presets-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
	gap: 0.75rem;
}

.preset-btn {
	display: flex;
	flex-direction: column;
	align-items: flex-start;
	gap: 0.25rem;
	padding: 0.75rem 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	text-align: left;
	color: var(--text-secondary);

	&:hover {
		border-color: var(--accent);
		transform: none;
		box-shadow: none;
		color: var(--text-secondary);
	}

	.preset-name {
		font-weight: 500;
		font-size: 0.875rem;
	}

	.preset-pattern {
		font-size: 0.75rem;
		color: var(--text-tertiary);
		word-break: break-all;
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
