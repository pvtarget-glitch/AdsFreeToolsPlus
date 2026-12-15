<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📊 CSV to JSON</h1>
			<p>Convert CSV data to JSON format</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">CSV Input</label>
					<textarea
						id="input"
						v-model="csv"
						placeholder="name,age,city&#10;John,25,New York&#10;Jane,30,Los Angeles"
						@input="convert"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="output">JSON Output</label>
					<textarea
						id="output"
						:value="json"
						readonly
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="options-section">
				<h3>⚙️ Options</h3>
				<div class="options-grid">
					<div class="option-item">
						<label for="delimiter">Delimiter</label>
						<select
							id="delimiter"
							v-model="options.delimiter"
							@change="convert"
						>
							<option value=",">Comma (,)</option>
							<option value=";">Semicolon (;)</option>
							<option value="\t">Tab</option>
							<option value="|">Pipe (|)</option>
						</select>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.hasHeader"
								@change="convert"
							/>
							First row is header
						</label>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.prettyPrint"
								@change="convert"
							/>
							Pretty print JSON
						</label>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.detectTypes"
								@change="convert"
							/>
							Auto-detect numbers/booleans
						</label>
					</div>
				</div>
			</div>

			<div class="actions">
				<button @click="convert" class="btn">🔄 Convert</button>
				<button @click="copyJSON" :disabled="!json" class="btn btn-outline">
					{{ copied ? '✓ Copied' : '📋 Copy JSON' }}
				</button>
				<button @click="downloadJSON" :disabled="!json" class="btn btn-outline">
					💾 Download .json
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div v-if="copied" class="message success">
				✓ JSON copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All conversion happens in your browser. Your data never leaves your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import { normalizeDelimiter } from '@/utils/conversion.js'
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const csv = ref('')
const json = ref('')
const error = ref('')
const copied = ref(false)

const options = ref({
	delimiter: ',',
	hasHeader: true,
	prettyPrint: true,
	detectTypes: true,
})

function convert() {
	if (!csv.value.trim()) {
		json.value = ''
		error.value = ''
		return
	}

	try {
		error.value = ''

		const lines = csv.value.trim().split('\n')
		if (lines.length === 0) {
			json.value = '[]'
			return
		}

		const delimiter = normalizeDelimiter(options.value.delimiter)

		let headers = []
		let dataLines = lines

		if (options.value.hasHeader) {
			headers = lines[0].split(delimiter).map(h => h.trim())
			dataLines = lines.slice(1)
		} else {
			// Generate generic headers
			const firstRow = lines[0].split(delimiter)
			headers = firstRow.map((_, i) => `column${i + 1}`)
		}

		const result = dataLines.map(line => {
			const values = line.split(delimiter).map(v => v.trim())
			const obj = {}

			headers.forEach((header, index) => {
				let value = values[index] || ''

				// Auto-detect types
				if (options.value.detectTypes) {
					// Try to parse as number
					if (!isNaN(value) && value !== '') {
						value = Number(value)
					}
					// Try to parse as boolean
					else if (value.toLowerCase() === 'true') {
						value = true
					} else if (value.toLowerCase() === 'false') {
						value = false
					}
					// Remove quotes if present
					else if (value.startsWith('"') && value.endsWith('"')) {
						value = value.slice(1, -1)
					}
				}

				obj[header] = value
			})

			return obj
		})

		json.value = options.value.prettyPrint
			? JSON.stringify(result, null, 2)
			: JSON.stringify(result)
	} catch (err) {
		error.value = 'Failed to parse CSV: ' + err.message
		json.value = ''
	}
}

async function copyJSON() {
	try {
		await navigator.clipboard.writeText(json.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function downloadJSON() {
	const blob = new Blob([json.value], { type: 'application/json' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = 'converted.json'
	a.click()
	URL.revokeObjectURL(url)
}

function clear() {
	csv.value = ''
	json.value = ''
	error.value = ''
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
	grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
	gap: 1.25rem;
}

.option-item {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	select {
		width: 100%;
	}

	&.checkbox {
		label {
			display: flex;
			align-items: center;
			gap: 0.5rem;
			cursor: pointer;
			margin: 0;

			input {
				width: auto;
			}
		}
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.error-message {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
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
