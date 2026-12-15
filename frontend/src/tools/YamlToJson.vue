<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔄 YAML to JSON</h1>
			<p>Convert YAML data to JSON format</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">YAML Input</label>
					<textarea
						id="input"
						v-model="yaml"
						placeholder="name: John Doe&#10;age: 25&#10;skills:&#10;  - JavaScript&#10;  - Python"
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
				<button @click="loadExample" class="btn btn-outline">
					📝 Load Example
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div v-if="copied" class="message success">
				✓ JSON copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 YAML Features Supported</h3>
				<ul>
					<li>Basic key-value pairs</li>
					<li>Lists and arrays</li>
					<li>Nested structures</li>
					<li>Multi-line strings</li>
					<li>Comments (ignored)</li>
					<li>Booleans and null values</li>
				</ul>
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
import DonateButton from '@/components/DonateButton.vue'
import jsyaml from 'js-yaml'
import { ref } from 'vue'

const yaml = ref('')
const json = ref('')
const error = ref('')
const copied = ref(false)

const options = ref({
	prettyPrint: true,
})

function convert() {
	if (!yaml.value.trim()) {
		json.value = ''
		error.value = ''
		return
	}

	try {
		error.value = ''

		const data = jsyaml.load(yaml.value)

		json.value = options.value.prettyPrint
			? JSON.stringify(data, null, 2)
			: JSON.stringify(data)
	} catch (err) {
		error.value = 'Failed to parse YAML: ' + err.message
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

function loadExample() {
	yaml.value = `# User Configuration
name: John Doe
age: 30
email: john@example.com

# Address
address:
  street: 123 Main St
  city: New York
  country: USA
  zipcode: 10001

# Skills
skills:
  - JavaScript
  - Python
  - Docker
  - Kubernetes

# Experience
experience:
  - company: Tech Corp
    role: Senior Developer
    years: 3
  - company: StartupXYZ
    role: Full Stack Developer
    years: 2

# Settings
settings:
  darkMode: true
  notifications: false
  language: en`
	convert()
}

function clear() {
	yaml.value = ''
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
		min-height: 350px;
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
	display: flex;
	gap: 1.5rem;
}

.option-item {
	&.checkbox {
		label {
			display: flex;
			align-items: center;
			gap: 0.5rem;
			font-size: 0.875rem;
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
