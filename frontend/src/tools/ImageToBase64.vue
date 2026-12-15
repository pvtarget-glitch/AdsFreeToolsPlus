<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🖼️ Image to Base64</h1>
			<p>Convert images to Base64 encoded strings</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<div
					class="drop-zone"
					:class="{ 'drag-over': isDragging }"
					@dragover.prevent="isDragging = true"
					@dragleave.prevent="isDragging = false"
					@drop.prevent="handleDrop"
				>
					<div v-if="!imagePreview" class="drop-zone-content">
						<span class="icon">📸</span>
						<p>Drag & drop an image here</p>
						<span class="or">or</span>
						<label for="file-input" class="btn"> Choose Image </label>
						<input
							id="file-input"
							type="file"
							accept="image/*"
							@change="handleFileSelect"
							hidden
						/>
						<small>Supports: JPG, PNG, GIF, WebP, SVG</small>
					</div>

					<div v-else class="preview-section">
						<img :src="imagePreview" alt="Preview" class="image-preview" />
						<div class="image-info">
							<p>
								<strong>{{ fileName }}</strong>
							</p>
							<p>{{ fileSize }} • {{ imageWidth }}×{{ imageHeight }}</p>
						</div>
						<button @click="clearImage" class="btn btn-secondary">
							Change Image
						</button>
					</div>
				</div>
			</div>

			<div v-if="base64Output" class="output-section">
				<div class="output-header">
					<label>Base64 Output</label>
					<div class="output-actions">
						<button
							@click="outputFormat = 'plain'"
							:class="{ active: outputFormat === 'plain' }"
							class="format-btn"
						>
							Plain
						</button>
						<button
							@click="outputFormat = 'data-uri'"
							:class="{ active: outputFormat === 'data-uri' }"
							class="format-btn"
						>
							Data URI
						</button>
						<button
							@click="outputFormat = 'css'"
							:class="{ active: outputFormat === 'css' }"
							class="format-btn"
						>
							CSS
						</button>
						<button
							@click="outputFormat = 'html'"
							:class="{ active: outputFormat === 'html' }"
							class="format-btn"
						>
							HTML
						</button>
					</div>
				</div>

				<textarea
					:value="formattedOutput"
					readonly
					spellcheck="false"
					class="base64-output"
				></textarea>

				<div class="actions">
					<button @click="copyOutput" class="btn">
						{{ copied ? '✓ Copied' : '📋 Copy' }}
					</button>
					<button @click="downloadBase64" class="btn btn-outline">
						💾 Download as .txt
					</button>
				</div>

				<div class="stats">
					<div class="stat-item">
						<span class="stat-label">Base64 size:</span>
						<span class="stat-value">{{ base64Size }}</span>
					</div>
					<div class="stat-item">
						<span class="stat-label">Increase:</span>
						<span class="stat-value">{{ sizeIncrease }}</span>
					</div>
				</div>
			</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="info-box">
				<h3>📚 About Base64 encoding</h3>
				<p>
					Base64 encoding converts binary data (like images) into ASCII text.
					This is useful for embedding images in HTML, CSS, or JSON without
					external files.
				</p>
				<p>
					<strong>Note:</strong> Base64 encoded images are approximately 33%
					larger than the original.
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Your image is processed locally. It never leaves your browser.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const isDragging = ref(false)
const imagePreview = ref(null)
const base64Output = ref('')
const fileName = ref('')
const fileSize = ref('')
const imageWidth = ref(0)
const imageHeight = ref(0)
const outputFormat = ref('data-uri')
const copied = ref(false)
const mimeType = ref('')

const formattedOutput = computed(() => {
	if (!base64Output.value) return ''

	switch (outputFormat.value) {
		case 'plain':
			return base64Output.value.split(',')[1] || base64Output.value
		case 'data-uri':
			return base64Output.value
		case 'css':
			return `background-image: url('${base64Output.value}');`
		case 'html':
			return `<img src="${base64Output.value}" alt="${fileName.value}">`
		default:
			return base64Output.value
	}
})

const base64Size = computed(() => {
	if (!base64Output.value) return '0 B'
	const bytes = base64Output.value.length
	return formatBytes(bytes)
})

const sizeIncrease = computed(() => {
	if (!base64Output.value) return '0%'
	const original = base64Output.value.length / 1.37 // Приблизительный размер оригинала
	const increase = (
		((base64Output.value.length - original) / original) *
		100
	).toFixed(1)
	return `+${increase}%`
})

function handleDrop(e) {
	isDragging.value = false
	const files = e.dataTransfer.files
	if (files.length > 0) {
		processFile(files[0])
	}
}

function handleFileSelect(e) {
	const files = e.target.files
	if (files.length > 0) {
		processFile(files[0])
	}
}

function processFile(file) {
	if (!file.type.startsWith('image/')) {
		alert('Please select an image file')
		return
	}

	fileName.value = file.name
	fileSize.value = formatBytes(file.size)
	mimeType.value = file.type

	const reader = new FileReader()

	reader.onload = e => {
		const result = e.target.result
		imagePreview.value = result
		base64Output.value = result

		// Get image dimensions
		const img = new Image()
		img.onload = () => {
			imageWidth.value = img.width
			imageHeight.value = img.height
		}
		img.src = result
	}

	reader.readAsDataURL(file)
}

function clearImage() {
	imagePreview.value = null
	base64Output.value = ''
	fileName.value = ''
	fileSize.value = ''
	imageWidth.value = 0
	imageHeight.value = 0
	copied.value = false
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(formattedOutput.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function downloadBase64() {
	const blob = new Blob([formattedOutput.value], { type: 'text/plain' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = `${fileName.value.split('.')[0]}_base64.txt`
	a.click()
	URL.revokeObjectURL(url)
}

function formatBytes(bytes) {
	if (bytes === 0) return '0 B'
	const k = 1024
	const sizes = ['B', 'KB', 'MB', 'GB']
	const i = Math.floor(Math.log(bytes) / Math.log(k))
	return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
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

.drop-zone {
	padding: 3rem 2rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	transition: all $transition-base;

	&.drag-over {
		border-color: var(--accent);
		background: var(--accent-light);
	}
}

.drop-zone-content {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 1rem;

	.icon {
		font-size: 3rem;
	}

	p {
		font-size: 1.125rem;
		color: var(--text-primary);
		margin: 0;
	}

	.or {
		font-size: 0.875rem;
		color: var(--text-tertiary);
	}

	small {
		font-size: 0.8125rem;
		color: var(--text-tertiary);
	}
}

.preview-section {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 1rem;
}

.image-preview {
	max-width: 100%;
	max-height: 300px;
	border-radius: var(--radius-md);
	box-shadow: var(--shadow-md);
}

.image-info {
	text-align: center;

	p {
		margin: 0.25rem 0;
		font-size: 0.875rem;
		color: var(--text-secondary);

		strong {
			color: var(--text-primary);
		}
	}
}

.output-section {
	margin-top: 2rem;
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
}

.output-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
	flex-wrap: wrap;
	gap: 1rem;

	label {
		font-weight: 600;
		margin: 0;
	}
}

.output-actions {
	display: flex;
	gap: 0.375rem;
	background: var(--bg-tertiary);
	padding: 0.25rem;
	border-radius: var(--radius-md);
}

.format-btn {
	padding: 0.375rem 0.75rem;
	font-size: 0.8125rem;
	font-weight: 500;
	background: transparent;
	color: var(--text-secondary);
	border: none;
	border-radius: calc(var(--radius-md) - 4px);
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

.base64-output {
	min-height: 150px;
	max-height: 300px;
	font-family: 'JetBrains Mono', 'Fira Code', monospace;
	font-size: 0.8125rem;
	line-height: 1.6;
	margin-bottom: 1rem;
}

.stats {
	display: flex;
	gap: 2rem;
	margin-top: 1rem;
	padding-top: 1rem;
	border-top: 1px solid var(--border);
}

.stat-item {
	display: flex;
	flex-direction: column;
	gap: 0.25rem;

	.stat-label {
		font-size: 0.8125rem;
		color: var(--text-tertiary);
	}

	.stat-value {
		font-size: 1rem;
		font-weight: 600;
		color: var(--text-primary);
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	flex-wrap: wrap;
}

.info-box {
	margin-top: 2rem;
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	p {
		font-size: 0.875rem;
		line-height: 1.6;
		margin-bottom: 0.75rem;

		&:last-child {
			margin-bottom: 0;
		}
	}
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
