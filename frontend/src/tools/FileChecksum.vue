<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🗃️ File Checksum (WASM)</h1>
			<p>Calculate hash digests for large files locally</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<input type="file" @change="handleFile" id="file-input" hidden />
				<label for="file-input" class="drop-zone">
					<div v-if="!file">
						<span class="icon">📁</span>
						<p>Select a file (Any size)</p>
					</div>
					<div v-else class="file-details">
						<span class="name">{{ file.name }}</span>
						<span class="size">{{ formatSize(file.size) }}</span>
						<button @click.prevent="clearFile" class="btn-clear">Change</button>
					</div>
				</label>
			</div>

			<div class="algorithms" v-if="file">
				<h3>Select Algorithms</h3>
				<div class="checkbox-grid">
					<label v-for="algo in algorithms" :key="algo">
						<input type="checkbox" v-model="selectedAlgos" :value="algo" />
						{{ algo.toUpperCase() }}
					</label>
				</div>
				<button
					@click="calculate"
					class="btn btn-calc"
					:disabled="isProcessing"
				>
					{{ isProcessing ? 'Calculating...' : 'Calculate Hashes' }}
				</button>
			</div>

			<div class="progress-bar" v-if="isProcessing">
				<div class="fill" :style="{ width: progress + '%' }"></div>
			</div>

			<div class="results-list" v-if="Object.keys(results).length">
				<div v-for="(hash, algo) in results" :key="algo" class="result-item">
					<span class="algo-name">{{ algo.toUpperCase() }}</span>
					<code class="hash-value">{{ hash }}</code>
					<button @click="copy(hash)" class="btn-icon">📋</button>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">⚡</span>
				<span
					>Powered by WebAssembly. Files are processed instantly without
					upload.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import {
	createCRC32,
	createMD5,
	createSHA1,
	createSHA256,
	createSHA512,
} from 'hash-wasm'
import { ref } from 'vue'

const file = ref(null)
const algorithms = ['md5', 'sha1', 'sha256', 'sha512', 'crc32']
const selectedAlgos = ref(['md5', 'sha256'])
const results = ref({})
const isProcessing = ref(false)
const progress = ref(0)

function handleFile(e) {
	file.value = e.target.files[0]
	results.value = {}
	progress.value = 0
}

function clearFile() {
	file.value = null
	results.value = {}
	progress.value = 0
}

async function calculate() {
	if (!file.value || !selectedAlgos.value.length) return
	isProcessing.value = true
	results.value = {}

	const chunkSize = 64 * 1024 * 1024 // 64MB chunks
	const totalChunks = Math.ceil(file.value.size / chunkSize)

	try {
		// Create instances for selected algos
		const hashers = []
		if (selectedAlgos.value.includes('md5'))
			hashers.push({ name: 'md5', instance: await createMD5() })
		if (selectedAlgos.value.includes('sha1'))
			hashers.push({ name: 'sha1', instance: await createSHA1() })
		if (selectedAlgos.value.includes('sha256'))
			hashers.push({ name: 'sha256', instance: await createSHA256() })
		if (selectedAlgos.value.includes('sha512'))
			hashers.push({ name: 'sha512', instance: await createSHA512() })
		if (selectedAlgos.value.includes('crc32'))
			hashers.push({ name: 'crc32', instance: await createCRC32() })

		// Init all
		hashers.forEach(h => h.instance.init())

		// Read file in chunks
		for (let i = 0; i < totalChunks; i++) {
			const start = i * chunkSize
			const end = Math.min(start + chunkSize, file.value.size)
			const blob = file.value.slice(start, end)
			const buffer = new Uint8Array(await blob.arrayBuffer())

			// Update all hashers
			hashers.forEach(h => h.instance.update(buffer))

			progress.value = Math.round(((i + 1) / totalChunks) * 100)
		}

		// Finalize
		hashers.forEach(h => {
			results.value[h.name] = h.instance.digest()
		})
	} catch (e) {
		alert('Error calculating hashes')
	} finally {
		isProcessing.value = false
	}
}

function copy(text) {
	navigator.clipboard.writeText(text)
}

const formatSize = bytes => {
	if (bytes === 0) return '0 B'
	const k = 1024
	const sizes = ['B', 'KB', 'MB', 'GB']
	const i = Math.floor(Math.log(bytes) / Math.log(k))
	return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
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

.drop-zone {
	display: block;
	padding: 3rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	text-align: center;
	cursor: pointer;

	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
	.file-details {
		.name {
			display: block;
			font-weight: 700;
			margin-bottom: 0.5rem;
		}
		.size {
			color: var(--text-secondary);
		}
		.btn-clear {
			color: var(--text-primary);
			display: block;
			margin: 1rem auto 0;
			padding: 0.5rem 1rem;
			background: var(--bg-tertiary);
			border: 1px solid var(--border);
			border-radius: 4px;
			cursor: pointer;
		}
	}
}

.algorithms {
	margin-top: 2rem;
	h3 {
		font-size: 1.1rem;
		margin-bottom: 1rem;
	}
	.checkbox-grid {
		display: flex;
		gap: 1.5rem;
		flex-wrap: wrap;
		margin-bottom: 1.5rem;
	}
	label {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		cursor: pointer;
		font-weight: 500;
		input {
			width: auto;
		}
	}
}

.btn-calc {
	width: 100%;
	padding: 1rem;
	font-size: 1.1rem;
}

.progress-bar {
	height: 6px;
	background: var(--bg-tertiary);
	border-radius: 3px;
	margin-top: 2rem;
	overflow: hidden;
	.fill {
		height: 100%;
		background: var(--accent);
		transition: width 0.2s;
	}
}

.results-list {
	margin-top: 2rem;
	display: flex;
	flex-direction: column;
	gap: 1rem;
}

.result-item {
	background: var(--bg-secondary);
	padding: 1rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--border);
	display: flex;
	align-items: center;
	gap: 1rem;

	.algo-name {
		font-weight: 700;
		min-width: 60px;
		color: var(--accent);
	}
	.hash-value {
		flex: 1;
		font-family: monospace;
		word-break: break-all;
		font-size: 0.9rem;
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

.privacy-note {
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: var(--radius-md);
	margin-top: 2rem;
	display: flex;
	gap: 0.5rem;
	font-size: 0.9rem;
}
</style>
