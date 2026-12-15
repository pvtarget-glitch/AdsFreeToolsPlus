<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔄 XML to JSON</h1>
			<p>Convert XML data to JSON format</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">XML Input</label>
					<textarea
						id="input"
						v-model="xml"
						placeholder="<root>&#10;  <person>&#10;    <name>John</name>&#10;    <age>25</age>&#10;  </person>&#10;</root>"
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

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.ignoreAttributes"
								@change="convert"
							/>
							Ignore XML attributes
						</label>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.textNodeName"
								@change="convert"
							/>
							Use "_text" for text nodes
						</label>
					</div>

					<div class="option-item checkbox">
						<label>
							<input
								type="checkbox"
								v-model="options.arrayMode"
								@change="convert"
							/>
							Always use arrays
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
import { ref } from 'vue'

const xml = ref('')
const json = ref('')
const error = ref('')
const copied = ref(false)

const options = ref({
	prettyPrint: true,
	ignoreAttributes: false,
	textNodeName: false,
	arrayMode: false,
})

function convert() {
	if (!xml.value.trim()) {
		json.value = ''
		error.value = ''
		return
	}

	try {
		error.value = ''

		const parser = new DOMParser()
		const xmlDoc = parser.parseFromString(xml.value, 'text/xml')

		// Check for parsing errors
		const parserError = xmlDoc.querySelector('parsererror')
		if (parserError) {
			throw new Error('Invalid XML structure')
		}

		const result = xmlToJson(xmlDoc.documentElement)

		json.value = options.value.prettyPrint
			? JSON.stringify(result, null, 2)
			: JSON.stringify(result)
	} catch (err) {
		error.value = 'Failed to parse XML: ' + err.message
		json.value = ''
	}
}

function xmlToJson(xml) {
	const obj = {}

	// Handle attributes
	if (
		xml.attributes &&
		xml.attributes.length > 0 &&
		!options.value.ignoreAttributes
	) {
		obj['@attributes'] = {}
		for (let i = 0; i < xml.attributes.length; i++) {
			const attr = xml.attributes[i]
			obj['@attributes'][attr.nodeName] = attr.nodeValue
		}
	}

	// Handle child nodes
	if (xml.hasChildNodes()) {
		const children = {}
		let hasElementChildren = false

		for (let i = 0; i < xml.childNodes.length; i++) {
			const child = xml.childNodes[i]

			if (child.nodeType === 1) {
				// Element node
				hasElementChildren = true
				const childName = child.nodeName
				const childValue = xmlToJson(child)

				if (children[childName]) {
					// Convert to array if multiple children with same name
					if (!Array.isArray(children[childName])) {
						children[childName] = [children[childName]]
					}
					children[childName].push(childValue)
				} else {
					children[childName] = options.value.arrayMode
						? [childValue]
						: childValue
				}
			} else if (child.nodeType === 3 || child.nodeType === 4) {
				// Text or CDATA node
				const text = child.nodeValue.trim()
				if (text) {
					if (options.value.textNodeName) {
						obj['_text'] = text
					} else {
						return text
					}
				}
			}
		}

		// Merge children into obj
		if (hasElementChildren) {
			Object.assign(obj, children)
		}
	}

	return Object.keys(obj).length > 0 ? obj : null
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
	xml.value = `<?xml version="1.0" encoding="UTF-8"?>
<library>
  <book id="1" category="fiction">
    <title>The Great Gatsby</title>
    <author>F. Scott Fitzgerald</author>
    <year>1925</year>
    <price>10.99</price>
  </book>
  <book id="2" category="non-fiction">
    <title>Sapiens</title>
    <author>Yuval Noah Harari</author>
    <year>2011</year>
    <price>15.99</price>
  </book>
</library>`
	convert()
}

function clear() {
	xml.value = ''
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
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1rem;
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
