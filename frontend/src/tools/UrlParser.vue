<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔗 URL Parser</h1>
			<p>Analyze and break down URLs into their components</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label>Enter URL</label>
				<div class="input-wrapper">
					<input
						v-model="urlInput"
						placeholder="https://example.com:8080/path/to/page?query=vue&sort=desc#section-2"
						@input="parse"
					/>
					<button @click="paste" class="btn-paste">Paste</button>
				</div>
			</div>

			<div v-if="parsed" class="results-section">
				<h3>🔍 Components</h3>
				<div class="grid-table">
					<div class="row" v-for="(value, key) in basicParts" :key="key">
						<div class="key">{{ key }}</div>
						<div class="value">
							<span v-if="value">{{ value }}</span>
							<span v-else class="empty">empty</span>
						</div>
						<button v-if="value" @click="copy(value)" class="btn-icon">
							📋
						</button>
					</div>
				</div>

				<div v-if="Object.keys(queryParams).length" class="params-section">
					<h3>❓ Query Parameters</h3>
					<div class="grid-table">
						<div class="row" v-for="(val, key) in queryParams" :key="key">
							<div class="key">{{ key }}</div>
							<div class="value">{{ val }}</div>
							<button @click="copy(val)" class="btn-icon">📋</button>
						</div>
					</div>
				</div>
			</div>

			<div v-if="error" class="error-msg">⚠️ Invalid URL</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, ref } from 'vue'

const urlInput = ref('')
const parsed = ref(null)
const error = ref(false)
const basicParts = ref({})
const queryParams = ref({})

function parse() {
	if (!urlInput.value) {
		parsed.value = null
		error.value = false
		return
	}

	try {
		const url = new URL(urlInput.value)
		error.value = false
		parsed.value = true

		basicParts.value = {
			Protocol: url.protocol,
			Hostname: url.hostname,
			Port: url.port,
			Path: url.pathname,
			Origin: url.origin,
			Hash: url.hash,
		}

		const params = {}
		url.searchParams.forEach((val, key) => {
			params[key] = val
		})
		queryParams.value = params
	} catch (e) {
		error.value = true
		parsed.value = null
	}
}

async function paste() {
	const text = await navigator.clipboard.readText()
	urlInput.value = text
	parse()
}

function copy(text) {
	navigator.clipboard.writeText(text)
}

onMounted(() => {
	// Demo URL
	if (!urlInput.value) {
		urlInput.value =
			'https://pvtarget-glitch.github.io/AdsFreeTools/?ref=demo&source=web#/tools/url-parser'
		parse()
	}
})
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

.input-section {
	margin-bottom: 2rem;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
	}
	.input-wrapper {
		display: flex;
		gap: 0.5rem;
		input {
			flex: 1;
			padding: 1rem;
			border: 1px solid var(--border);
			background: var(--bg-secondary);
			color: var(--text-primary);
			border-radius: var(--radius-md);
			font-family: monospace;
		}
		.btn-paste {
			padding: 0 1.5rem;
			background: var(--bg-tertiary);
			border: 1px solid var(--border);
			border-radius: var(--radius-md);
			cursor: pointer;
			color: var(--text-secondary);
			&:hover {
				background: var(--bg-secondary);
			}
		}
	}
}

.results-section {
	h3 {
		font-size: 1.1rem;
		margin-bottom: 1rem;
		margin-top: 2rem;
		border-bottom: 1px solid var(--border);
		padding-bottom: 0.5rem;
	}
}

.grid-table {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	overflow: hidden;

	.row {
		display: flex;
		align-items: center;
		padding: 0.75rem 1rem;
		border-bottom: 1px solid var(--border);
		&:last-child {
			border-bottom: none;
		}

		.key {
			width: 120px;
			font-weight: 600;
			color: var(--text-secondary);
			font-size: 0.9rem;
		}
		.value {
			flex: 1;
			font-family: monospace;
			word-break: break-all;
			color: var(--text-primary);
		}
		.empty {
			color: var(--text-tertiary);
			font-style: italic;
		}
		.btn-icon {
			background: none;
			border: none;
			cursor: pointer;
			opacity: 0.5;
			&:hover {
				opacity: 1;
			}
		}
	}
}

.error-msg {
	margin-top: 1rem;
	color: var(--error);
	background: rgba(255, 0, 0, 0.1);
	padding: 1rem;
	border-radius: var(--radius-md);
}

@media (max-width: $mobile) {
	.input-wrapper {
		flex-direction: column;

		.btn-paste {
			width: 100%;
			padding: 0.75rem;
		}
	}
}
</style>
