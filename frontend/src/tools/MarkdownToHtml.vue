<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📝 Markdown to HTML</h1>
			<p>Convert Markdown syntax to clean HTML</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">Markdown</label>
					<textarea
						id="input"
						v-model="markdown"
						placeholder="# Hello World&#10;&#10;This is **bold** and *italic*"
						@input="convert"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<div class="label-with-tabs">
						<label>Output</label>
						<div class="tabs">
							<button
								@click="viewMode = 'html'"
								:class="{ active: viewMode === 'html' }"
								class="tab"
							>
								HTML
							</button>
							<button
								@click="viewMode = 'preview'"
								:class="{ active: viewMode === 'preview' }"
								class="tab"
							>
								Preview
							</button>
						</div>
					</div>

					<textarea
						v-if="viewMode === 'html'"
						id="output"
						:value="html"
						readonly
						spellcheck="false"
					></textarea>

					<div v-else class="preview" v-html="html"></div>
				</div>
			</div>

			<div class="actions">
				<button @click="copyHtml" :disabled="!html" class="btn">
					{{ copied ? '✓ Copied HTML' : 'Copy HTML' }}
				</button>
				<button @click="downloadHtml" :disabled="!html" class="btn btn-outline">
					Download HTML
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="copied" class="message success">
				✓ HTML copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All conversion happens in your browser. Your markdown never leaves
					your device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import { ref } from 'vue'

const markdown = ref('')
const html = ref('')
const viewMode = ref('html')
const copied = ref(false)

// Настройка marked для безопасности
marked.setOptions({
	breaks: true,
	gfm: true,
	headerIds: false,
	mangle: false,
})

function convert() {
	try {
		html.value = DOMPurify.sanitize(marked(markdown.value), {
		USE_PROFILES: { html: true },
		FORBID_TAGS: ['style', 'img', 'video', 'audio', 'source', 'link', 'form'],
		FORBID_ATTR: ['style', 'srcset'],
	})
	} catch {
	}
}

async function copyHtml() {
	try {
		await navigator.clipboard.writeText(html.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function downloadHtml() {
	const blob = new Blob([html.value], { type: 'text/html' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = 'converted.html'
	a.click()
	URL.revokeObjectURL(url)
}

function clear() {
	markdown.value = ''
	html.value = ''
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

	@media (max-width: $tablet) {
		grid-template-columns: 1fr;
	}
}

.editor-panel {
	display: flex;
	flex-direction: column;

	textarea {
		flex: 1;
		min-height: 400px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.label-with-tabs {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.5rem;
}

.tabs {
	display: flex;
	gap: 0;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);
	padding: 2px;

	.tab {
		padding: 0.375rem 0.75rem;
		font-size: 0.8125rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-sm) - 2px);
		cursor: pointer;
		transition: all $transition-fast;

		&.active {
			background: var(--bg-secondary);
			color: var(--accent);
			box-shadow: var(--shadow-sm);
		}

		&:hover:not(.active) {
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
	}
}

.preview {
	flex: 1;
	min-height: 400px;
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	overflow-y: auto;

	:deep(h1),
	:deep(h2),
	:deep(h3) {
		margin-top: 1.5rem;
		margin-bottom: 0.5rem;

		&:first-child {
			margin-top: 0;
		}
	}

	:deep(p) {
		margin-bottom: 1rem;
	}

	:deep(code) {
		background: var(--bg-tertiary);
		padding: 0.2em 0.4em;
		border-radius: var(--radius-sm);
	}

	:deep(pre) {
		background: var(--bg-tertiary);
		padding: 1rem;
		border-radius: var(--radius-md);
		overflow-x: auto;

		code {
			background: none;
			padding: 0;
		}
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-top: 1.25rem;
	flex-wrap: wrap;
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	margin-top: 2rem;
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
