<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🖼️ PDF to Images</h1>
			<p>Convert PDF pages to image files</p>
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
					<div v-if="!pdfFile" class="drop-zone-content">
						<span class="icon">📄</span>
						<p>Drag & drop a PDF file here</p>
						<span class="or">or</span>
						<label for="file-input" class="btn"> Choose PDF </label>
						<input
							id="file-input"
							type="file"
							accept=".pdf"
							@change="handleFileSelect"
							hidden
						/>
						<small>Maximum file size: 10MB</small>
					</div>

					<div v-else class="file-info">
						<span class="file-icon">📄</span>
						<div class="file-details">
							<p class="file-name">{{ pdfFile.name }}</p>
							<p class="file-size">{{ formatFileSize(pdfFile.size) }}</p>
						</div>
						<button @click="clearFile" class="btn-clear">×</button>
					</div>
				</div>
			</div>

			<div
				v-if="pdfFile && !isProcessing && images.length === 0"
				class="settings-section"
			>
				<h3>⚙️ Export Settings</h3>
				<div class="settings-grid">
					<div class="setting-item">
						<label for="scale">Quality (DPI)</label>
						<select id="scale" v-model.number="settings.scale">
							<option :value="1">72 DPI (Screen)</option>
							<option :value="2">144 DPI (Standard)</option>
							<option :value="3">216 DPI (High)</option>
							<option :value="4">288 DPI (Very High)</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="format">Image Format</label>
						<select id="format" v-model="settings.format">
							<option value="png">PNG (Lossless)</option>
							<option value="jpeg">JPEG (Smaller file)</option>
						</select>
					</div>

					<div class="setting-item" v-if="settings.format === 'jpeg'">
						<label for="quality">JPEG Quality: {{ settings.quality }}%</label>
						<input
							id="quality"
							type="range"
							v-model.number="settings.quality"
							min="50"
							max="100"
						/>
					</div>
				</div>

				<button @click="convertPDF" class="btn btn-convert">
					🔄 Convert to Images
				</button>
			</div>

			<div v-if="isProcessing" class="processing">
				<div class="spinner"></div>
				<p>Converting PDF to images...</p>
				<p class="progress-text">Page {{ currentPage }} of {{ totalPages }}</p>
			</div>

			<div v-if="images.length > 0" class="results-section">
				<div class="results-header">
					<h3>✅ Converted Images ({{ images.length }})</h3>
					<div class="bulk-actions">
						<button @click="downloadAll" class="btn">💾 Download All</button>
					</div>
				</div>

				<div class="images-grid">
					<div v-for="(image, index) in images" :key="index" class="image-item">
						<img :src="image.url" :alt="`Page ${index + 1}`" />
						<div class="image-footer">
							<span>Page {{ index + 1 }}</span>
							<button @click="downloadImage(image, index)" class="btn-download">
								⬇️
							</button>
						</div>
					</div>
				</div>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>PDF is processed in your browser. The file never leaves your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import JSZip from 'jszip'
import * as pdfjsLib from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'

import { ref } from 'vue'

pdfjsLib.GlobalWorkerOptions.workerSrc = workerUrl

const isDragging = ref(false)
const pdfFile = ref(null)
const images = ref([])
const isProcessing = ref(false)
const currentPage = ref(0)
const totalPages = ref(0)
const error = ref('')

const settings = ref({
	scale: 2,
	format: 'png',
	quality: 85,
})

function handleDrop(e) {
	isDragging.value = false
	const files = e.dataTransfer.files
	if (files.length > 0 && files[0].type === 'application/pdf') {
		processFile(files[0])
	} else {
		error.value = 'Please drop a PDF file'
	}
}

function handleFileSelect(e) {
	const files = e.target.files
	if (files.length > 0) {
		processFile(files[0])
	}
}

function processFile(file) {
	error.value = ''

	if (file.size > 10 * 1024 * 1024) {
		error.value = 'File is too large. Maximum size is 10MB.'
		return
	}

	if (file.type !== 'application/pdf') {
		error.value = 'Please select a PDF file'
		return
	}

	pdfFile.value = file
}

async function convertPDF() {
	isProcessing.value = true
	images.value = []
	currentPage.value = 0
	error.value = ''

	try {
		const arrayBuffer = await pdfFile.value.arrayBuffer()
		const pdf = await pdfjsLib.getDocument({ data: arrayBuffer, isEvalSupported: false }).promise

		totalPages.value = pdf.numPages

		for (let i = 1; i <= pdf.numPages; i++) {
			currentPage.value = i

			const page = await pdf.getPage(i)
			const viewport = page.getViewport({ scale: settings.value.scale })

			const canvas = document.createElement('canvas')
			const context = canvas.getContext('2d')
			canvas.width = viewport.width
			canvas.height = viewport.height

			await page.render({
				canvasContext: context,
				viewport: viewport,
			}).promise

			const imageUrl =
				settings.value.format === 'png'
					? canvas.toDataURL('image/png')
					: canvas.toDataURL('image/jpeg', settings.value.quality / 100)

			images.value.push({
				url: imageUrl,
				page: i,
			})
		}
	} catch (err) {
		error.value =
			'Failed to convert PDF. The file may be corrupted or password-protected.'
	} finally {
		isProcessing.value = false
	}
}

function clearFile() {
	pdfFile.value = null
	images.value = []
	error.value = ''
	currentPage.value = 0
	totalPages.value = 0
}

function downloadImage(image, index) {
	const a = document.createElement('a')
	a.href = image.url
	const ext = settings.value.format === 'png' ? 'png' : 'jpg'
	a.download = `page-${index + 1}.${ext}`
	a.click()
}

async function downloadAll() {
	const zip = new JSZip()
	const ext = settings.value.format === 'png' ? 'png' : 'jpg'

	images.value.forEach((image, index) => {
		const base64Data = image.url.split(',')[1]
		zip.file(`page-${index + 1}.${ext}`, base64Data, { base64: true })
	})

	const blob = await zip.generateAsync({ type: 'blob' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = `${pdfFile.value.name.replace('.pdf', '')}_images.zip`
	a.click()
	URL.revokeObjectURL(url)
}

function formatFileSize(bytes) {
	if (bytes === 0) return '0 B'
	const k = 1024
	const sizes = ['B', 'KB', 'MB']
	const i = Math.floor(Math.log(bytes) / Math.log(k))
	return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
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
	margin-bottom: 2rem;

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

.file-info {
	display: flex;
	align-items: center;
	gap: 1rem;
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.file-icon {
		font-size: 2rem;
	}

	.file-details {
		flex: 1;

		.file-name {
			font-weight: 600;
			margin: 0 0 0.25rem 0;
		}

		.file-size {
			font-size: 0.875rem;
			color: var(--text-secondary);
			margin: 0;
		}
	}

	.btn-clear {
		width: 32px;
		height: 32px;
		padding: 0;
		font-size: 1.5rem;
		background: transparent;
		color: var(--text-tertiary);
		border: 1px solid var(--border);

		&:hover {
			color: var(--error);
			border-color: var(--error);
			background: transparent;
			transform: none;
			box-shadow: none;
		}
	}
}

.settings-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.settings-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
	gap: 1.25rem;
	margin-bottom: 1.5rem;
}

.setting-item {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	select {
		width: 100%;
	}

	input[type='range'] {
		width: 100%;
		height: 6px;
		border-radius: 3px;
		background: var(--bg-tertiary);

		&::-webkit-slider-thumb {
			appearance: none;
			width: 16px;
			height: 16px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}
}

.btn-convert {
	width: 100%;
	font-size: 1rem;
}

.processing {
	text-align: center;
	padding: 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	p {
		margin: 0.5rem 0 0 0;
		color: var(--text-secondary);
	}

	.progress-text {
		font-size: 0.875rem;
		color: var(--text-tertiary);
	}
}

.spinner {
	width: 40px;
	height: 40px;
	margin: 0 auto 1rem;
	border: 4px solid var(--bg-tertiary);
	border-top-color: var(--accent);
	border-radius: 50%;
	animation: spin 0.8s linear infinite;
}

@keyframes spin {
	to {
		transform: rotate(360deg);
	}
}

.results-section {
	margin-bottom: 2rem;
}

.results-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1.5rem;

	h3 {
		font-size: 1rem;
		margin: 0;
	}
}

.images-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
	gap: 1rem;
}

.image-item {
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	overflow: hidden;
	background: var(--bg-secondary);

	img {
		width: 100%;
		display: block;
		border-bottom: 1px solid var(--border);
	}

	.image-footer {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 0.75rem;

		span {
			font-size: 0.875rem;
			font-weight: 500;
		}
	}

	.btn-download {
		padding: 0.375rem 0.75rem;
		font-size: 0.875rem;
		background: var(--accent);

		&:hover {
			background: var(--accent-hover);
			transform: none;
		}
	}
}

.error-message {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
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
