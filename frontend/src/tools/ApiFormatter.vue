<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📡 API Response Formatter</h1>
			<p>Beautify and validate JSON responses</p>
		</header>

		<div class="tool-content">
			<div class="editor-panel">
				<div class="panel-header">
					<label>Raw JSON</label>
					<div class="actions">
						<button @click="paste" class="btn-sm">Paste</button>
						<button @click="clear" class="btn-sm btn-outline">Clear</button>
					</div>
				</div>
				<textarea
					v-model="input"
					placeholder='{"status":"ok","data":[]}'
					spellcheck="false"
				></textarea>
			</div>

			<div class="result-panel">
				<div class="panel-header">
					<label>Formatted Output</label>
					<div class="actions">
						<button @click="copy" :disabled="!formatted" class="btn-sm">
							Copy
						</button>
					</div>
				</div>

				<div v-if="error" class="error-box">❌ Invalid JSON: {{ error }}</div>

				<pre v-else class="code-block">{{ formatted }}</pre>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const error = ref(null)

const formatted = computed(() => {
	if (!input.value) return ''
	try {
		error.value = null
		return JSON.stringify(JSON.parse(input.value), null, 2)
	} catch (e) {
		error.value = e.message
		return null
	}
})

async function paste() {
	const text = await navigator.clipboard.readText()
	input.value = text
}

function clear() {
	input.value = ''
}

function copy() {
	navigator.clipboard.writeText(formatted.value)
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

.tool-content {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1.5rem;
	margin-bottom: 2rem;

	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
}

.editor-panel,
.result-panel {
	display: flex;
	flex-direction: column;
}

.panel-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.5rem;
	label {
		font-weight: 600;
		font-size: 0.9rem;
	}
}

.btn-sm {
	padding: 0.25rem 0.75rem;
	font-size: 0.8rem;
	border-radius: 4px;
	border: 1px solid var(--border);
	background: var(--bg-tertiary);
	cursor: pointer;
	margin-left: 0.5rem;
	color: var(--text-secondary);
	&:hover {
		background: var(--bg-secondary);
		border-color: var(--accent);
	}
}

textarea {
	flex: 1;
	min-height: 400px;
	padding: 1rem;
	font-family: monospace;
	font-size: 0.9rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	color: var(--text-primary);
	line-height: 1.5;
	resize: vertical;
}

.code-block {
	flex: 1;
	min-height: 400px;
	margin: 0;
	padding: 1rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	overflow: auto;
	font-family: monospace;
	font-size: 0.9rem;
	color: var(--text-primary);
}

.error-box {
	background: rgba(255, 0, 0, 0.1);
	color: var(--error);
	padding: 1rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--error);
}
</style>
