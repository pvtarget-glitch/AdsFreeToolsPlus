<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔤 HTML Entities Encoder/Decoder</h1>
			<p>Convert special characters to HTML entities and back</p>
		</header>

		<div class="tool-content">
			<div class="mode-switch">
				<button @click="mode = 'encode'" :class="{ active: mode === 'encode' }">
					Encode →
				</button>
				<button @click="mode = 'decode'" :class="{ active: mode === 'decode' }">
					← Decode
				</button>
			</div>

			<div class="editor-grid">
				<div class="editor-panel">
					<label>{{
						mode === 'encode' ? 'Plain Text' : 'HTML Entities'
					}}</label>
					<textarea
						v-model="input"
						:placeholder="placeholder"
						@input="convert"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label>{{
						mode === 'encode' ? 'HTML Entities' : 'Plain Text'
					}}</label>
					<textarea :value="output" readonly spellcheck="false"></textarea>
				</div>
			</div>

			<div class="options-section">
				<h3>⚙️ Encoding Options</h3>
				<div class="options-grid">
					<label class="option">
						<input
							type="checkbox"
							v-model="options.encodeQuotes"
							@change="convert"
						/>
						Encode quotes (" → &amp;quot;)
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.encodeApostrophe"
							@change="convert"
						/>
						Encode apostrophe (' → &amp;apos;)
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.encodeNonAscii"
							@change="convert"
						/>
						Encode non-ASCII characters
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.useNumeric"
							@change="convert"
						/>
						Use numeric entities (&amp;#60; instead of &amp;lt;)
					</label>
				</div>
			</div>

			<div class="actions">
				<button @click="copyOutput" :disabled="!output" class="btn">
					{{ copied ? '✓ Copied' : '📋 Copy Result' }}
				</button>
				<button @click="swapMode" class="btn btn-outline">🔄 Swap</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="reference-section">
				<h3>📚 Common HTML Entities</h3>
				<div class="reference-grid">
					<div
						v-for="entity in commonEntities"
						:key="entity.char"
						class="entity-item"
						@click="insertEntity(entity)"
					>
						<span class="entity-char">{{ entity.char }}</span>
						<code class="entity-name">{{ entity.name }}</code>
						<code class="entity-numeric">{{ entity.numeric }}</code>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All encoding/decoding happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const placeholder = computed(() => {
	return mode.value === 'encode'
		? '<div class="test">'
		: '&lt;div class=&quot;test&quot;&gt;'
})

const mode = ref('encode')
const input = ref('')
const output = ref('')
const copied = ref(false)

const options = ref({
	encodeQuotes: true,
	encodeApostrophe: true,
	encodeNonAscii: false,
	useNumeric: false,
})

const commonEntities = [
	{ char: '<', name: '&lt;', numeric: '&#60;' },
	{ char: '>', name: '&gt;', numeric: '&#62;' },
	{ char: '&', name: '&amp;', numeric: '&#38;' },
	{ char: '"', name: '&quot;', numeric: '&#34;' },
	{ char: "'", name: '&apos;', numeric: '&#39;' },
	{ char: ' ', name: '&nbsp;', numeric: '&#160;' },
	{ char: '©', name: '&copy;', numeric: '&#169;' },
	{ char: '®', name: '&reg;', numeric: '&#174;' },
	{ char: '™', name: '&trade;', numeric: '&#8482;' },
	{ char: '€', name: '&euro;', numeric: '&#8364;' },
	{ char: '£', name: '&pound;', numeric: '&#163;' },
	{ char: '¥', name: '&yen;', numeric: '&#165;' },
	{ char: '°', name: '&deg;', numeric: '&#176;' },
	{ char: '±', name: '&plusmn;', numeric: '&#177;' },
	{ char: '×', name: '&times;', numeric: '&#215;' },
	{ char: '÷', name: '&divide;', numeric: '&#247;' },
	{ char: '←', name: '&larr;', numeric: '&#8592;' },
	{ char: '→', name: '&rarr;', numeric: '&#8594;' },
	{ char: '↑', name: '&uarr;', numeric: '&#8593;' },
	{ char: '↓', name: '&darr;', numeric: '&#8595;' },
	{ char: '•', name: '&bull;', numeric: '&#8226;' },
	{ char: '…', name: '&hellip;', numeric: '&#8230;' },
	{ char: '—', name: '&mdash;', numeric: '&#8212;' },
	{ char: '–', name: '&ndash;', numeric: '&#8211;' },
]

const namedEntities = {
	'<': '&lt;',
	'>': '&gt;',
	'&': '&amp;',
	'"': '&quot;',
	"'": '&apos;',
	' ': '&nbsp;',
}

function convert() {
	if (!input.value) {
		output.value = ''
		return
	}

	if (mode.value === 'encode') {
		output.value = encode(input.value)
	} else {
		output.value = decode(input.value)
	}
}

function encode(text) {
	let result = ''

	for (let i = 0; i < text.length; i++) {
		const char = text[i]
		const code = char.charCodeAt(0)

		// Always encode < > &
		if (char === '<' || char === '>' || char === '&') {
			result += options.value.useNumeric ? `&#${code};` : namedEntities[char]
		}
		// Optionally encode quotes
		else if (char === '"' && options.value.encodeQuotes) {
			result += options.value.useNumeric ? `&#${code};` : '&quot;'
		}
		// Optionally encode apostrophe
		else if (char === "'" && options.value.encodeApostrophe) {
			result += options.value.useNumeric ? `&#${code};` : '&apos;'
		}
		// Optionally encode non-ASCII
		else if (code > 127 && options.value.encodeNonAscii) {
			result += `&#${code};`
		}
		// Keep other characters as-is
		else {
			result += char
		}
	}

	return result
}

function decode(text) {
	// Decode numeric entities (decimal and hex)
	let result = text.replace(/&#(\d+);/g, (match, dec) => {
		return String.fromCharCode(parseInt(dec, 10))
	})

	result = result.replace(/&#x([0-9a-fA-F]+);/g, (match, hex) => {
		return String.fromCharCode(parseInt(hex, 16))
	})

	// Decode named entities
	const namedEntityMap = {
		'&lt;': '<',
		'&gt;': '>',
		'&amp;': '&',
		'&quot;': '"',
		'&apos;': "'",
		'&nbsp;': ' ',
		'&copy;': '©',
		'&reg;': '®',
		'&trade;': '™',
		'&euro;': '€',
		'&pound;': '£',
		'&yen;': '¥',
		'&deg;': '°',
		'&plusmn;': '±',
		'&times;': '×',
		'&divide;': '÷',
		'&larr;': '←',
		'&rarr;': '→',
		'&uarr;': '↑',
		'&darr;': '↓',
		'&bull;': '•',
		'&hellip;': '…',
		'&mdash;': '—',
		'&ndash;': '–',
	}

	for (const [entity, char] of Object.entries(namedEntityMap)) {
		result = result.split(entity).join(char)
	}

	return result
}

function swapMode() {
	mode.value = mode.value === 'encode' ? 'decode' : 'encode'
	const temp = input.value
	input.value = output.value
	output.value = temp
}

function insertEntity(entity) {
	const entityStr = options.value.useNumeric ? entity.numeric : entity.name
	input.value += entity.char
	convert()
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(output.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {}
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

.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 0.25rem;
	max-width: 280px;

	button {
		flex: 1;
		padding: 0.75rem 1rem;
		font-size: 0.875rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
		}

		&:hover:not(.active) {
			background: var(--bg-tertiary);
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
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
		min-height: 200px;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.9375rem;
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
	grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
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

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.reference-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.reference-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
	gap: 0.5rem;
}

.entity-item {
	display: flex;
	flex-direction: column;
	align-items: center;
	padding: 0.75rem 0.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-sm);
	cursor: pointer;
	transition: all $transition-fast;

	&:hover {
		border-color: var(--accent);
		background: var(--accent-light);
	}

	.entity-char {
		font-size: 1.25rem;
		font-weight: 600;
		color: var(--text-primary);
		margin-bottom: 0.25rem;
	}

	.entity-name {
		font-size: 0.75rem;
		color: var(--accent);
		margin-bottom: 0.125rem;
	}

	.entity-numeric {
		font-size: 0.6875rem;
		color: var(--text-tertiary);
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
