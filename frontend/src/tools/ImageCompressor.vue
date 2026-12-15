<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📉 Image Compressor</h1>
			<p>Compress JPG, PNG, and WEBP images locally</p>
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
					<div v-if="!originalImage" class="drop-zone-content">
						<span class="icon">📸</span>
						<p>Drag & drop an image here</p>
						<span class="or">or</span>
						<label for="file-input" class="btn">Choose Image</label>
						<input
							id="file-input"
							type="file"
							accept="image/*"
							@change="handleFile"
							hidden
						/>
					</div>

					<div v-else class="preview-container">
						<div class="image-comparison">
							<div class="img-box">
								<span class="badge">Original</span>
								<img :src="originalImage" alt="Original" />
								<p>{{ formatSize(originalSize) }}</p>
							</div>
							<div class="arrow">➝</div>
							<div class="img-box">
								<span class="badge success">Compressed</span>
								<img :src="compressedImage" alt="Compressed" />
								<p>
									{{ formatSize(compressedSize) }}
									<span class="savings">(-{{ savings }}%)</span>
								</p>
							</div>
						</div>
						<button @click="clear" class="btn btn-outline btn-sm">
							Change Image
						</button>
					</div>
				</div>
			</div>

			<div v-if="originalImage" class="controls-section">
				<h3>⚙️ Compression Settings</h3>
				<div class="control-group">
					<label>Quality: {{ quality }}%</label>
					<input
						type="range"
						v-model.number="quality"
						min="1"
						max="100"
						@input="compress"
					/>
				</div>

				<div class="actions">
					<button @click="download" class="btn">💾 Download Image</button>
				</div>
			</div>

			<div class="info-box">
				<h3>📚 How it works</h3>
				<p>
					This tool uses the browser's built-in Canvas API to reduce image
					quality and file size. It supports JPEG, PNG, and WEBP formats.
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Compression happens 100% in your browser. No files are
					uploaded.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const isDragging = ref(false)
const quality = ref(80)
const originalImage = ref(null)
const compressedImage = ref(null)
const originalSize = ref(0)
const compressedSize = ref(0)
const savings = ref(0)
let fileName = ''
let fileType = ''

function handleDrop(e) {
	isDragging.value = false
	const file = e.dataTransfer.files[0]
	if (file) processFile(file)
}

function handleFile(e) {
	const file = e.target.files[0]
	if (file) processFile(file)
}

function processFile(file) {
	if (!file.type.startsWith('image/')) return
	fileName = file.name
	fileType = file.type
	originalSize.value = file.size

	const reader = new FileReader()
	reader.onload = e => {
		originalImage.value = e.target.result
		compress()
	}
	reader.readAsDataURL(file)
}

function compress() {
	const img = new Image()
	img.src = originalImage.value
	img.onload = () => {
		const canvas = document.createElement('canvas')
		canvas.width = img.width
		canvas.height = img.height
		const ctx = canvas.getContext('2d')
		ctx.drawImage(img, 0, 0)

		// Determine type (default to jpeg if png to allow compression)
		const type = fileType === 'image/png' ? 'image/jpeg' : fileType

		canvas.toBlob(
			blob => {
				compressedSize.value = blob.size
				savings.value = Math.max(
					0,
					Math.round(
						((originalSize.value - blob.size) / originalSize.value) * 100,
					),
				)
				compressedImage.value = URL.createObjectURL(blob)
			},
			type,
			quality.value / 100,
		)
	}
}

function download() {
	const a = document.createElement('a')
	a.href = compressedImage.value
	a.download = `compressed-${fileName.split('.')[0]}.jpg`
	a.click()
}

function clear() {
	originalImage.value = null
	compressedImage.value = null
}

const formatSize = bytes => {
	if (bytes === 0) return '0 B'
	const k = 1024
	const sizes = ['B', 'KB', 'MB']
	const i = Math.floor(Math.log(bytes) / Math.log(k))
	return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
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
		margin-bottom: 0.5rem;
	}
	p {
		color: var(--text-secondary);
	}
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
	padding: 3rem 2rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	transition: all 0.2s;
	text-align: center;

	&.drag-over {
		border-color: var(--accent);
		background: var(--accent-light);
	}
	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
	.or {
		display: block;
		margin: 1rem 0;
		color: var(--text-tertiary);
		font-size: 0.9rem;
	}
}

.image-comparison {
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 2rem;
	margin-bottom: 1.5rem;

	@media (max-width: 768px) {
		flex-direction: column;
		gap: 1rem;
	}
}

.img-box {
	position: relative;
	background: var(--bg-tertiary);
	padding: 0.5rem;
	border-radius: var(--radius-md);

	img {
		max-width: 100%;
		max-height: 200px;
		display: block;
		border-radius: 4px;
	}
	p {
		margin-top: 0.5rem;
		font-size: 0.9rem;
		font-weight: 500;
	}

	.badge {
		position: absolute;
		top: -10px;
		left: -10px;
		background: #475569;
		color: #ffffff;
		font-size: 0.75rem;
		padding: 0.2rem 0.5rem;
		border-radius: 4px;
		&.success {
			background: #047857;
		}
	}
}

.arrow {
	font-size: 2rem;
	color: var(--text-tertiary);
}
.controls-section {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	margin-top: 2rem;
	border: 1px solid var(--border);
}
.savings {
	color: var(--success);
	font-weight: bold;
}

.info-box,
.privacy-note {
	background: var(--bg-tertiary);
	padding: 1.25rem;
	border-radius: var(--radius-md);
	margin-top: 2rem;
}
.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	font-size: 0.9rem;
}
</style>
