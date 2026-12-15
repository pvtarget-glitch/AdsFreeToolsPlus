<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📑 PDF Merger</h1>
			<p>Combine multiple PDF files into one document</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<input
					type="file"
					@change="handleFiles"
					id="pdf-input"
					accept=".pdf"
					multiple
					hidden
				/>
				<label for="pdf-input" class="drop-zone">
					<span class="icon">➕</span>
					<p>Add PDF Files</p>
				</label>
			</div>

			<div v-if="files.length" class="file-list">
				<h3>Files to Merge ({{ files.length }})</h3>
				<!-- Здесь можно добавить Drag & Drop для сортировки -->
				<div v-for="(file, index) in files" :key="index" class="file-item">
					<span class="num">{{ index + 1 }}</span>
					<span class="name">{{ file.name }}</span>
					<button @click="remove(index)" class="btn-remove">×</button>
				</div>

				<button @click="merge" class="btn btn-lg" :disabled="isProcessing">
					{{ isProcessing ? 'Merging...' : 'Merge PDFs' }}
				</button>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>PDFs are merged in your browser using pdf-lib.</span>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { PDFDocument } from 'pdf-lib'
import { ref } from 'vue'

const files = ref([])
const isProcessing = ref(false)

function handleFiles(e) {
	const newFiles = Array.from(e.target.files)
	files.value = [...files.value, ...newFiles]
	e.target.value = '' // Reset input
}

function remove(index) {
	files.value.splice(index, 1)
}

async function merge() {
	if (files.value.length < 2) {
		alert('Please select at least 2 PDF files')
		return
	}

	isProcessing.value = true

	try {
		const mergedPdf = await PDFDocument.create()

		for (const file of files.value) {
			const arrayBuffer = await file.arrayBuffer()
			const pdf = await PDFDocument.load(arrayBuffer)
			const copiedPages = await mergedPdf.copyPages(pdf, pdf.getPageIndices())
			copiedPages.forEach(page => mergedPdf.addPage(page))
		}

		const pdfBytes = await mergedPdf.save()
		const blob = new Blob([pdfBytes], { type: 'application/pdf' })
		const url = URL.createObjectURL(blob)
		const link = document.createElement('a')
		link.href = url
		link.download = 'merged.pdf'
		link.click()
	} catch (e) {
		alert('Error merging PDFs. Ensure files are valid.')
	} finally {
		isProcessing.value = false
	}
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
	padding: 2rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	text-align: center;
	cursor: pointer;
	margin-bottom: 2rem;
	transition: 0.2s;
	&:hover {
		background: var(--bg-tertiary);
		border-color: var(--accent);
	}
	.icon {
		font-size: 2rem;
		display: block;
		margin-bottom: 0.5rem;
	}
}

.file-list {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 1.5rem;

	h3 {
		margin-bottom: 1rem;
		font-size: 1.1rem;
	}
}

.file-item {
	display: flex;
	align-items: center;
	padding: 0.75rem;
	background: var(--bg-tertiary);
	border-radius: 8px;
	margin-bottom: 0.5rem;

	.num {
		font-weight: 700;
		color: var(--accent);
		margin-right: 1rem;
		width: 20px;
	}
	.name {
		flex: 1;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.btn-remove {
		background: none;
		border: none;
		font-size: 1.5rem;
		color: var(--text-tertiary);
		cursor: pointer;
		&:hover {
			color: var(--error);
		}
	}
}

.btn-lg {
	width: 100%;
	margin-top: 1rem;
	padding: 1rem;
	font-size: 1.1rem;
	border-radius: 8px;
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
