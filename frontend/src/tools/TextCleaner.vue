<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🧹 Text Cleaner</h1>
			<p>Clean and format messy text instantly</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">Input Text</label>
					<textarea
						id="input"
						v-model="input"
						placeholder="Paste messy text here..."
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="output">Cleaned Text</label>
					<textarea
						id="output"
						:value="output"
						readonly
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="options-section">
				<h3>🔧 Cleaning Options</h3>
				<div class="options-grid">
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeExtraSpaces"
							@change="clean"
						/>
						Remove extra spaces
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeExtraLineBreaks"
							@change="clean"
						/>
						Remove extra line breaks
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeEmptyLines"
							@change="clean"
						/>
						Remove empty lines
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeDuplicateLines"
							@change="clean"
						/>
						Remove duplicate lines
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.trimLines"
							@change="clean"
						/>
						Trim whitespace from lines
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeSpecialChars"
							@change="clean"
						/>
						Remove special characters
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeNumbers"
							@change="clean"
						/>
						Remove numbers
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeEmails"
							@change="clean"
						/>
						Remove email addresses
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.removeUrls"
							@change="clean"
						/>
						Remove URLs
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.sortLines"
							@change="clean"
						/>
						Sort lines alphabetically
					</label>
				</div>
			</div>

			<div class="quick-actions">
				<button @click="cleanAll" class="btn">🧹 Clean All</button>
				<button @click="resetOptions" class="btn btn-outline">
					Reset Options
				</button>
				<button @click="copyOutput" :disabled="!output" class="btn btn-outline">
					{{ copied ? '✓ Copied' : '📋 Copy' }}
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div class="stats" v-if="input || output">
				<div class="stat-row">
					<span class="stat-label">Before:</span>
					<span class="stat-value"
						>{{ inputStats.chars }} chars, {{ inputStats.words }} words,
						{{ inputStats.lines }} lines</span
					>
				</div>
				<div class="stat-row">
					<span class="stat-label">After:</span>
					<span class="stat-value"
						>{{ outputStats.chars }} chars, {{ outputStats.words }} words,
						{{ outputStats.lines }} lines</span
					>
				</div>
				<div class="stat-row improvement">
					<span class="stat-label">Improvement:</span>
					<span class="stat-value">{{ improvement }}% reduction</span>
				</div>
			</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All text cleaning happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const output = ref('')
const copied = ref(false)

const options = ref({
	removeExtraSpaces: true,
	removeExtraLineBreaks: true,
	removeEmptyLines: false,
	removeDuplicateLines: false,
	trimLines: true,
	removeSpecialChars: false,
	removeNumbers: false,
	removeEmails: false,
	removeUrls: false,
	sortLines: false,
})

const inputStats = computed(() => {
	return {
		chars: input.value.length,
		words: input.value
			.trim()
			.split(/\s+/)
			.filter(w => w).length,
		lines: input.value.split('\n').length,
	}
})

const outputStats = computed(() => {
	return {
		chars: output.value.length,
		words: output.value
			.trim()
			.split(/\s+/)
			.filter(w => w).length,
		lines: output.value.split('\n').length,
	}
})

const improvement = computed(() => {
	if (!input.value) return 0
	const reduction =
		((input.value.length - output.value.length) / input.value.length) * 100
	return Math.max(0, reduction.toFixed(1))
})

function clean() {
	let text = input.value

	if (options.value.removeExtraSpaces) {
		text = text.replace(/ +/g, ' ')
	}

	if (options.value.trimLines) {
		text = text
			.split('\n')
			.map(line => line.trim())
			.join('\n')
	}

	if (options.value.removeExtraLineBreaks) {
		text = text.replace(/\n{3,}/g, '\n\n')
	}

	if (options.value.removeEmptyLines) {
		text = text
			.split('\n')
			.filter(line => line.trim())
			.join('\n')
	}

	if (options.value.removeDuplicateLines) {
		const lines = text.split('\n')
		const unique = [...new Set(lines)]
		text = unique.join('\n')
	}

	if (options.value.removeSpecialChars) {
		text = text.replace(/[^\w\s\n]/g, '')
	}

	if (options.value.removeNumbers) {
		text = text.replace(/\d+/g, '')
	}

	if (options.value.removeEmails) {
		text = text.replace(
			/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/g,
			'',
		)
	}

	if (options.value.removeUrls) {
		text = text.replace(/https?:\/\/[^\s]+/g, '')
	}

	if (options.value.sortLines) {
		const lines = text.split('\n')
		lines.sort((a, b) => a.localeCompare(b))
		text = lines.join('\n')
	}

	output.value = text.trim()
}

function cleanAll() {
	Object.keys(options.value).forEach(key => {
		if (key !== 'sortLines') {
			options.value[key] = true
		}
	})
	clean()
}

function resetOptions() {
	options.value = {
		removeExtraSpaces: true,
		removeExtraLineBreaks: true,
		removeEmptyLines: false,
		removeDuplicateLines: false,
		trimLines: true,
		removeSpecialChars: false,
		removeNumbers: false,
		removeEmails: false,
		removeUrls: false,
		sortLines: false,
	}
	clean()
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(output.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function clear() {
	input.value = ''
	output.value = ''
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1100px;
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

.editor-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;
	margin-bottom: 1.5rem;

	@media (max-width: $tablet) {
		grid-template-columns: 1fr;
	}
}

.editor-panel {
	display: flex;
	flex-direction: column;

	label {
		margin-bottom: 0.5rem;
	}

	textarea {
		flex: 1;
		min-height: 300px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.options-section {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	margin-bottom: 1.5rem;

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.options-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 0.75rem;
}

.option {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	font-size: 0.875rem;
	cursor: pointer;

	input {
		width: auto;
	}
}

.quick-actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 1.5rem;
	flex-wrap: wrap;
}

.stats {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;
}

.stat-row {
	display: flex;
	justify-content: space-between;
	padding: 0.5rem 0;
	font-size: 0.875rem;

	.stat-label {
		font-weight: 500;
		color: var(--text-secondary);
	}

	.stat-value {
		color: var(--text-primary);
	}

	&.improvement {
		padding-top: 0.75rem;
		border-top: 1px solid var(--border);

		.stat-value {
			color: var(--success);
			font-weight: 600;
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
