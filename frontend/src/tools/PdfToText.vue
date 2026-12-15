<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📄 PDF to Text</h1>
			<p>Extract text content from PDF files</p>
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

			<div v-if="isProcessing" class="processing">
				<div class="spinner"></div>
				<p>Extracting text from PDF...</p>
				<p class="progress-text">Page {{ currentPage }} of {{ totalPages }}</p>
			</div>

			<div v-if="extractedText && !isProcessing" class="output-section">
				<div class="output-header">
					<h3>📝 Extracted Text</h3>
					<div class="output-stats">
						<span>{{ wordCount }} words</span>
						<span>{{ charCount }} characters</span>
						<span>{{ totalPages }} pages</span>
					</div>
				</div>

				<textarea
					v-model="extractedText"
					readonly
					class="text-output"
				></textarea>

				<div class="actions">
					<button @click="copyText" class="btn">
						{{ copied ? '✓ Copied' : '📋 Copy Text' }}
					</button>
					<button @click="downloadText" class="btn btn-outline">
						💾 Download as .txt
					</button>
				</div>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div v-if="copied" class="message success">
				✓ Text copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 About PDF Text Extraction</h3>
				<p>
					This tool extracts text from PDF files using Mozilla's PDF.js library.
					It works best with text-based PDFs. Scanned PDFs (images) won't work
					as they require OCR (Optical Character Recognition).
				</p>
				<p><strong>Limitations:</strong></p>
				<ul>
					<li>Cannot extract text from scanned/image PDFs</li>
					<li>Formatting may not be preserved</li>
					<li>Tables and columns may not align properly</li>
				</ul>
			</div>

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
import * as pdfjsLib from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'

import { computed, ref } from 'vue'

pdfjsLib.GlobalWorkerOptions.workerSrc = workerUrl

const isDragging = ref(false)
const pdfFile = ref(null)
const extractedText = ref('')
const isProcessing = ref(false)
const currentPage = ref(0)
const totalPages = ref(0)
const error = ref('')
const copied = ref(false)

const wordCount = computed(() => {
	return extractedText.value.split(/\s+/).filter(w => w).length
})

const charCount = computed(() => {
	return extractedText.value.length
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
	extractText()
}

async function extractText() {
	isProcessing.value = true
	extractedText.value = ''
	currentPage.value = 0

	try {
		const arrayBuffer = await pdfFile.value.arrayBuffer()
		const pdf = await pdfjsLib.getDocument({ data: arrayBuffer, isEvalSupported: false }).promise

		totalPages.value = pdf.numPages
		let fullText = ''

		for (let i = 1; i <= pdf.numPages; i++) {
			currentPage.value = i

			const page = await pdf.getPage(i)
			const textContent = await page.getTextContent()

			const pageText = textContent.items.map(item => item.str).join(' ')

			fullText += `\n--- Page ${i} ---\n\n${pageText}\n`
		}

		extractedText.value = fullText.trim()
	} catch (err) {
		error.value =
			'Failed to extract text from PDF. The file may be corrupted or password-protected.'
	} finally {
		isProcessing.value = false
	}
}

function clearFile() {
	pdfFile.value = null
	extractedText.value = ''
	error.value = ''
	currentPage.value = 0
	totalPages.value = 0
}

async function copyText() {
	try {
		await navigator.clipboard.writeText(extractedText.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {}
}

function downloadText() {
	const blob = new Blob([extractedText.value], { type: 'text/plain' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = `${pdfFile.value.name.replace('.pdf', '')}_extracted.txt`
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

.output-section {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 1.5rem;
	margin-bottom: 2rem;
}

.output-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
	padding-bottom: 1rem;
	border-bottom: 1px solid var(--border);

	h3 {
		font-size: 1rem;
		margin: 0;
	}

	.output-stats {
		display: flex;
		gap: 1rem;
		font-size: 0.875rem;
		color: var(--text-secondary);
	}
}

.text-output {
	min-height: 300px;
	max-height: 500px;
	font-family: 'JetBrains Mono', 'Fira Code', monospace;
	font-size: 0.875rem;
	line-height: 1.6;
	margin-bottom: 1rem;
}

.actions {
	display: flex;
	gap: 0.625rem;
	flex-wrap: wrap;
}

.error-message {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
}

.info-box {
	margin-bottom: 2rem;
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

	ul {
		margin: 0.5rem 0 0 1.25rem;

		li {
			font-size: 0.875rem;
			margin: 0.25rem 0;
		}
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
