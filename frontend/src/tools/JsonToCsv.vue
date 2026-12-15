<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📊 JSON to CSV</h1>
			<p>Convert JSON data to CSV format</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">JSON Input</label>
					<textarea
						id="input"
						v-model="json"
						placeholder='[{"name":"John","age":25,"city":"New York"},{"name":"Jane","age":30,"city":"Los Angeles"}]'
						@input="convert"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="output">CSV Output</label>
					<textarea
						id="output"
						:value="csv"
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
								v-model="options.includeHeader"
								@change="convert"
							/>
							Include header row
						</label>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.quoteStrings"
								@change="convert"
							/>
							Quote string values
						</label>
					</div>

					<div class="option-item">
						<label for="newline">Line Ending</label>
						<select id="newline" v-model="options.newline" @change="convert">
							<option value="\n">LF (Unix)</option>
							<option value="\r\n">CRLF (Windows)</option>
						</select>
					</div>
				</div>
			</div>

			<div class="actions">
				<button @click="convert" class="btn">🔄 Convert</button>
				<button @click="copyCSV" :disabled="!csv" class="btn btn-outline">
					{{ copied ? '✓ Copied' : '📋 Copy CSV' }}
				</button>
				<button @click="downloadCSV" :disabled="!csv" class="btn btn-outline">
					💾 Download .csv
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div v-if="copied" class="message success">✓ CSV copied to clipboard</div>

			<div class="info-box">
				<h3>📚 Supported JSON formats</h3>
				<p><strong>Array of objects:</strong></p>
				<code>[{"name": "John", "age": 25}, {"name": "Jane", "age": 30}]</code>
				<p><strong>Nested objects will be flattened:</strong></p>
				<code>[{"user": {"name": "John"}, "age": 25}]</code>
				<p>→ Becomes: <code>user.name,age</code></p>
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

const json = ref('')
const csv = ref('')
const error = ref('')
const copied = ref(false)

const options = ref({
	delimiter: ',',
	includeHeader: true,
	quoteStrings: true,
	newline: '\n',
})

function convert() {
	if (!json.value.trim()) {
		csv.value = ''
		error.value = ''
		return
	}

	try {
		error.value = ''

		const data = JSON.parse(json.value)

		if (!Array.isArray(data)) {
			error.value = 'JSON must be an array of objects'
			csv.value = ''
			return
		}

		if (data.length === 0) {
			csv.value = ''
			return
		}

		// Flatten nested objects and collect all unique keys
		const flatData = data.map(obj => flattenObject(obj))
		const allKeys = [...new Set(flatData.flatMap(obj => Object.keys(obj)))]

		const delimiter = normalizeDelimiter(options.value.delimiter)
		const lines = []

		// Add header
		if (options.value.includeHeader) {
			lines.push(
				allKeys.map(key => escapeCSVValue(key, delimiter)).join(delimiter),
			)
		}

		// Add data rows
		flatData.forEach(row => {
			const values = allKeys.map(key => {
				const value = row[key] !== undefined ? String(row[key]) : ''
				return escapeCSVValue(value, delimiter)
			})
			lines.push(values.join(delimiter))
		})

		csv.value = lines.join(options.value.newline)
	} catch (err) {
		error.value = 'Invalid JSON: ' + err.message
		csv.value = ''
	}
}

function flattenObject(obj, prefix = '') {
	const flattened = {}

	for (const key in obj) {
		const value = obj[key]
		const newKey = prefix ? `${prefix}.${key}` : key

		if (value !== null && typeof value === 'object' && !Array.isArray(value)) {
			Object.assign(flattened, flattenObject(value, newKey))
		} else if (Array.isArray(value)) {
			flattened[newKey] = JSON.stringify(value)
		} else {
			flattened[newKey] = value
		}
	}

	return flattened
}

function escapeCSVValue(value, delimiter) {
	const strValue = String(value)

	// Check if quoting is needed
	const needsQuotes =
		options.value.quoteStrings ||
		strValue.includes(delimiter) ||
		strValue.includes('"') ||
		strValue.includes('\n') ||
		strValue.includes('\r')

	if (needsQuotes) {
		// Escape quotes by doubling them
		return '"' + strValue.replace(/"/g, '""') + '"'
	}

	return strValue
}

async function copyCSV() {
	try {
		await navigator.clipboard.writeText(csv.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function downloadCSV() {
	const blob = new Blob([csv.value], { type: 'text/csv' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = 'converted.csv'
	a.click()
	URL.revokeObjectURL(url)
}

function clear() {
	json.value = ''
	csv.value = ''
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
		margin: 0.5rem 0;

		strong {
			color: var(--text-primary);
		}
	}

	code {
		display: block;
		margin: 0.5rem 0;
		padding: 0.5rem;
		background: var(--bg-secondary);
		border-radius: var(--radius-sm);
		font-size: 0.8125rem;
		overflow-x: auto;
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
