<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🐌 Slug Generator</h1>
			<p>Convert titles and text into SEO-friendly URL slugs</p>
		</header>

		<div class="tool-content">
			<div class="editor-panel">
				<label>Input Text</label>
				<textarea
					v-model="input"
					placeholder="e.g. Hello World! How to Code in 2024?"
					@input="generate"
				></textarea>
			</div>

			<div class="options-row">
				<label class="checkbox">
					<input type="checkbox" v-model="removeNumbers" @change="generate" />
					Remove Numbers
				</label>
				<div class="separator-group">
					<span>Separator:</span>
					<button
						@click="setSeparator('-')"
						:class="{ active: separator === '-' }"
					>
						-
					</button>
					<button
						@click="setSeparator('_')"
						:class="{ active: separator === '_' }"
					>
						_
					</button>
				</div>
			</div>

			<div class="result-panel">
				<label>Generated Slug</label>
				<div class="result-box">
					<input type="text" v-model="slug" readonly />
					<button @click="copy" class="btn-copy">
						{{ copied ? '✓' : '📋' }}
					</button>
				</div>
			</div>

			<div class="info-box">
				<h3>What is a slug?</h3>
				<p>
					A slug is the part of a URL that identifies a particular page on a
					website in a readable form. e.g.
					<code>pvtarget-glitch.github.io/AdsFreeTools/#/tools/<strong>slug-generator</strong></code>
				</p>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const input = ref('')
const slug = ref('')
const separator = ref('-')
const removeNumbers = ref(false)
const copied = ref(false)

function setSeparator(char) {
	separator.value = char
	generate()
}

function generate() {
	let text = input.value.toLowerCase().trim()

	if (removeNumbers.value) {
		text = text.replace(/[0-9]/g, '')
	}

	// Replace special chars
	const sets = [
		{ to: 'a', from: '[ÀÁÂÃÄÅÆĀĂĄĄ]' },
		{ to: 'c', from: '[ÇĆĈĊČ]' },
		{ to: 'e', from: '[ÈÉÊËĒĔĖĘĚ]' },
		{ to: 'i', from: '[ÌÍÎÏĨĪĬĮİ]' },
		{ to: 'n', from: '[ÑŃŅŇ]' },
		{ to: 'o', from: '[ÒÓÔÕÖØŌŎŐ]' },
		{ to: 'u', from: '[ÙÚÛÜŨŪŬŮŰŲ]' },
		{ to: 'y', from: '[ÝŶŸ]' },
		{ to: 's', from: '[ŚŜŞŠ]' },
	]

	sets.forEach(set => {
		text = text.replace(new RegExp(set.from, 'gi'), set.to)
	})

	slug.value = text
		.toString()
		.replace(/\s+/g, separator.value) // Replace spaces with separator
		.replace(/&/g, `${separator.value}and${separator.value}`) // Replace & with 'and'
		.replace(/[^\w\-]+/g, '') // Remove all non-word chars
		.replace(/\-\-+/g, separator.value) // Replace multiple separators
		.replace(/^-+/, '') // Trim start
		.replace(/-+$/, '') // Trim end

	if (separator.value === '_') {
		slug.value = slug.value.replace(/-/g, '_')
	}
}

function copy() {
	navigator.clipboard.writeText(slug.value)
	copied.value = true
	setTimeout(() => (copied.value = false), 2000)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
	margin: 0 auto;
}
.tool-header {
	margin-bottom: 2rem;
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	&:hover {
		color: var(--accent);
	}
}

.editor-panel {
	margin-bottom: 1rem;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
	}
	textarea {
		width: 100%;
		height: 120px;
		padding: 1rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		font-size: 1rem;
		color: var(--text-primary);
	}
}

.options-row {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 2rem;
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: var(--radius-md);

	.checkbox {
		input[type=checkbox] { width: 18px; height: 18px; flex-shrink: 0; margin: 0; padding: 0; }
		display: flex;
		align-items: center;
		gap: 0.5rem;
		cursor: pointer;
	}

	.separator-group {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		button {
			width: 30px;
			height: 30px;
			border: 1px solid var(--border);
			background: var(--bg-secondary);
			border-radius: 4px;
			color: var(--text-secondary);
			cursor: pointer;
			&.active {
				background: var(--accent);
				color: var(--on-accent);
				border-color: var(--accent);
			}
		}
	}
}

.result-box {
	display: flex;
	gap: 0.5rem;
	input {
		flex: 1;
		padding: 1rem;
		font-size: 1.2rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		color: var(--accent);
		font-family: monospace;
	}
	.btn-copy {
		padding: 0 1.5rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		font-size: 1.2rem;
		cursor: pointer;
		&:hover {
			background: var(--bg-tertiary);
		}
	}
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	margin-top: 3rem;
	h3 {
		margin-bottom: 0.5rem;
		font-size: 1rem;
	}
	p {
		font-size: 0.9rem;
		color: var(--text-secondary);
	}
}

@media (max-width: $mobile) {
	.options-row {
		flex-direction: column;
		gap: 1rem;
	}

	.result-box {
		flex-direction: column;

		.btn-copy {
			width: 100%;
			padding: 0.75rem;
		}
	}
}
</style>
