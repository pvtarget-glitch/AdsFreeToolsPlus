<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔄 JSON to YAML</h1>
			<p>Convert JSON objects to YAML format</p>
		</header>

		<div class="tool-content">
			<div class="grid-editor">
				<div class="col">
					<label>JSON Input</label>
					<textarea
						v-model="json"
						placeholder='{"key": "value"}'
						@input="convert"
					></textarea>
				</div>
				<div class="col">
					<label>YAML Output</label>
					<textarea v-model="yaml" readonly></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="copy" class="btn" :disabled="!yaml">Copy YAML</button>
				<button @click="clear" class="btn btn-outline">Clear</button>
			</div>

			<div v-if="error" class="error-msg">⚠️ {{ error }}</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import jsyaml from 'js-yaml' // Используем ту же библиотеку
import { ref } from 'vue'

const json = ref('')
const yaml = ref('')
const error = ref('')

function convert() {
	if (!json.value) {
		yaml.value = ''
		error.value = ''
		return
	}

	try {
		const obj = JSON.parse(json.value)
		yaml.value = jsyaml.dump(obj)
		error.value = ''
	} catch (e) {
		error.value = e.message
	}
}

function copy() {
	navigator.clipboard.writeText(yaml.value)
}
function clear() {
	json.value = ''
	yaml.value = ''
	error.value = ''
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

.grid-editor {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;
	margin-bottom: 1.5rem;

	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}

	.col {
		display: flex;
		flex-direction: column;
		label {
			font-weight: 600;
			margin-bottom: 0.5rem;
		}
		textarea {
			flex: 1;
			min-height: 400px;
			padding: 1rem;
			font-family: monospace;
			border-radius: var(--radius-md);
			border: 1px solid var(--border);
			background: var(--bg-secondary);
			color: var(--text-primary);
			resize: vertical;
		}
	}
}

.actions {
	display: flex;
	gap: 1rem;
}
.error-msg {
	margin-top: 1rem;
	color: var(--error);
	background: rgba(255, 0, 0, 0.1);
	padding: 1rem;
	border-radius: 8px;
}
</style>
