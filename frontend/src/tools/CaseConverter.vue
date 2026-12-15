<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔤 Case Converter</h1>
			<p>Convert text between different letter cases</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="input">Input Text</label>
				<textarea
					id="input"
					v-model="input"
					placeholder="Enter your text here..."
					@input="convertAll"
					spellcheck="false"
				></textarea>
			</div>

			<div class="results-grid">
				<div v-for="format in formats" :key="format.name" class="format-card">
					<div class="format-header">
						<span class="format-name">{{ format.name }}</span>
						<button @click="copyResult(format.result)" class="btn-copy">
							{{ copiedValue === format.result ? '✓' : '📋' }}
						</button>
					</div>
					<div class="format-example">{{ format.example }}</div>
					<div class="format-result">{{ format.result || '—' }}</div>
				</div>
			</div>

			<div class="stats" v-if="input">
				<span class="stat">Characters: {{ input.length }}</span>
				<span class="stat">Words: {{ wordCount }}</span>
				<span class="stat">Lines: {{ lineCount }}</span>
			</div>

			<div v-if="copiedValue" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All conversions happen in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import { graphemes } from '@/utils/unicode.js'
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const copiedValue = ref(null)

const wordCount = computed(() => {
	return input.value
		.trim()
		.split(/\s+/)
		.filter(w => w).length
})

const lineCount = computed(() => {
	return input.value.split('\n').length
})

const formats = computed(() => {
	const text = input.value

	return [
		{
			name: 'UPPERCASE',
			example: 'HELLO WORLD',
			result: text.toUpperCase(),
		},
		{
			name: 'lowercase',
			example: 'hello world',
			result: text.toLowerCase(),
		},
		{
			name: 'Title Case',
			example: 'Hello World',
			result: toTitleCase(text),
		},
		{
			name: 'Sentence case',
			example: 'Hello world',
			result: toSentenceCase(text),
		},
		{
			name: 'camelCase',
			example: 'helloWorld',
			result: toCamelCase(text),
		},
		{
			name: 'PascalCase',
			example: 'HelloWorld',
			result: toPascalCase(text),
		},
		{
			name: 'snake_case',
			example: 'hello_world',
			result: toSnakeCase(text),
		},
		{
			name: 'kebab-case',
			example: 'hello-world',
			result: toKebabCase(text),
		},
		{
			name: 'CONSTANT_CASE',
			example: 'HELLO_WORLD',
			result: toConstantCase(text),
		},
		{
			name: 'aLtErNaTiNg CaSe',
			example: 'hElLo WoRlD',
			result: toAlternatingCase(text),
		},
		{
			name: 'iNVERSE cASE',
			example: 'hELLO wORLD',
			result: toInverseCase(text),
		},
		{
			name: 'dot.case',
			example: 'hello.world',
			result: toDotCase(text),
		},
	]
})

function toTitleCase(str) {
	return str.toLowerCase().replace(/\b\w/g, char => char.toUpperCase())
}

function toSentenceCase(str) {
	return str
		.toLowerCase()
		.replace(/(^\s*\w|[.!?]\s*\w)/g, char => char.toUpperCase())
}

function toCamelCase(str) {
	return str
		.replace(/[^a-zA-Z0-9]+(.)/g, (match, chr) => chr.toUpperCase())
		.replace(/^[A-Z]/, char => char.toLowerCase())
}

function toPascalCase(str) {
	return str
		.replace(/[^a-zA-Z0-9]+(.)/g, (match, chr) => chr.toUpperCase())
		.replace(/^[a-z]/, char => char.toUpperCase())
}

function toSnakeCase(str) {
	return str
		.replace(/([A-Z])/g, '_$1')
		.replace(/[^a-zA-Z0-9]+/g, '_')
		.replace(/^_+|_+$/g, '')
		.toLowerCase()
}

function toKebabCase(str) {
	return str
		.replace(/([A-Z])/g, '-$1')
		.replace(/[^a-zA-Z0-9]+/g, '-')
		.replace(/^-+|-+$/g, '')
		.toLowerCase()
}

function toConstantCase(str) {
	return toSnakeCase(str).toUpperCase()
}

function toAlternatingCase(str) {
	return graphemes(str)
		.map((char, i) => (i % 2 === 0 ? char.toLowerCase() : char.toUpperCase()))
		.join('')
}

function toInverseCase(str) {
	return graphemes(str)
		.map(char =>
			char === char.toUpperCase() ? char.toLowerCase() : char.toUpperCase(),
		)
		.join('')
}

function toDotCase(str) {
	return str
		.replace(/([A-Z])/g, '.$1')
		.replace(/[^a-zA-Z0-9]+/g, '.')
		.replace(/^\.+|\.+$/g, '')
		.toLowerCase()
}

function convertAll() {
	// Triggers reactive update
}

async function copyResult(value) {
	try {
		await navigator.clipboard.writeText(value)
		copiedValue.value = value
		setTimeout(() => (copiedValue.value = null), 2000)
	} catch (err) {
		console.error('Failed to copy:', err)
	}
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

.input-section {
	margin-bottom: 2rem;

	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 150px;
		font-size: 1rem;
		line-height: 1.6;
	}
}

.results-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
	gap: 1rem;
	margin-bottom: 2rem;
}

.format-card {
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	transition: all $transition-base;

	&:hover {
		border-color: var(--accent);
		box-shadow: var(--shadow-md);
	}
}

.format-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.5rem;
}

.format-name {
	font-size: 0.875rem;
	font-weight: 600;
	color: var(--text-primary);
}

.btn-copy {
	padding: 0.25rem 0.5rem;
	font-size: 0.75rem;
	background: transparent;
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-tertiary);
		transform: none;
		box-shadow: none;
	}
}

.format-example {
	font-size: 0.75rem;
	color: var(--text-tertiary);
	margin-bottom: 0.5rem;
	font-style: italic;
}

.format-result {
	font-family: 'JetBrains Mono', monospace;
	font-size: 0.9375rem;
	color: var(--text-primary);
	word-break: break-word;
	min-height: 1.5rem;
}

.stats {
	display: flex;
	gap: 2rem;
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	.stat {
		font-size: 0.875rem;
		color: var(--text-secondary);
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
