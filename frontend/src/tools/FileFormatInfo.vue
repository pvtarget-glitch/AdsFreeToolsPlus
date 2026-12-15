<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔍 File Format Analyzer</h1>
			<p>Detect file type and get detailed information</p>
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
					<div v-if="!file" class="drop-zone-content">
						<span class="icon">📁</span>
						<p>Drag & drop any file here</p>
						<span class="or">or</span>
						<label for="file-input" class="btn"> Choose File </label>
						<input
							id="file-input"
							type="file"
							@change="handleFileSelect"
							hidden
						/>
						<small>Any file type • Maximum 100MB</small>
					</div>

					<div v-else class="file-preview">
						<div class="file-icon-large">{{ fileIcon }}</div>
						<p class="file-name">{{ file.name }}</p>
						<button @click="clearFile" class="btn btn-outline btn-sm">
							Choose Another File
						</button>
					</div>
				</div>
			</div>

			<div v-if="fileInfo" class="info-section">
				<h3>📊 File Information</h3>

				<div class="info-grid">
					<div class="info-card">
						<h4>🏷️ Basic Info</h4>
						<div class="info-item">
							<span>File Name:</span>
							<strong>{{ fileInfo.name }}</strong>
						</div>
						<div class="info-item">
							<span>File Size:</span>
							<strong>{{ fileInfo.sizeFormatted }}</strong>
						</div>
						<div class="info-item">
							<span>MIME Type:</span>
							<strong>{{ fileInfo.mimeType || 'Unknown' }}</strong>
						</div>
						<div class="info-item">
							<span>Extension:</span>
							<strong>{{ fileInfo.extension || 'None' }}</strong>
						</div>
						<div class="info-item">
							<span>Last Modified:</span>
							<strong>{{ fileInfo.lastModified }}</strong>
						</div>
					</div>

					<div class="info-card">
						<h4>🔐 File Signature</h4>
						<div class="info-item">
							<span>Magic Bytes:</span>
							<code>{{ fileInfo.magicBytes }}</code>
						</div>
						<div class="info-item">
							<span>Detected Type:</span>
							<strong :class="typeClass">{{ fileInfo.detectedType }}</strong>
						</div>
						<div class="info-item">
							<span>Category:</span>
							<strong>{{ fileInfo.category }}</strong>
						</div>
					</div>

					<div class="info-card" v-if="fileInfo.isImage && imageInfo">
						<h4>🖼️ Image Details</h4>
						<div class="info-item">
							<span>Dimensions:</span>
							<strong>{{ imageInfo.width }} × {{ imageInfo.height }}px</strong>
						</div>
						<div class="info-item">
							<span>Aspect Ratio:</span>
							<strong>{{ imageInfo.aspectRatio }}</strong>
						</div>
						<div class="info-item">
							<span>Total Pixels:</span>
							<strong>{{ imageInfo.totalPixels }}</strong>
						</div>
						<div class="image-preview">
							<img :src="imagePreview" alt="Preview" />
						</div>
					</div>

					<div class="info-card" v-if="fileInfo.isText && textInfo">
						<h4>📝 Text File Details</h4>
						<div class="info-item">
							<span>Lines:</span>
							<strong>{{ textInfo.lines }}</strong>
						</div>
						<div class="info-item">
							<span>Words:</span>
							<strong>{{ textInfo.words }}</strong>
						</div>
						<div class="info-item">
							<span>Characters:</span>
							<strong>{{ textInfo.characters }}</strong>
						</div>
						<div class="info-item">
							<span>Encoding:</span>
							<strong>{{ textInfo.encoding }}</strong>
						</div>
					</div>
				</div>

				<div class="format-details">
					<h4>📚 Format Information</h4>
					<p>{{ fileInfo.description }}</p>
					<div v-if="fileInfo.commonUses" class="common-uses">
						<strong>Common uses:</strong> {{ fileInfo.commonUses }}
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>File is analyzed locally in your browser. It never leaves your
					device.</span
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
const file = ref(null)
const fileInfo = ref(null)
const imageInfo = ref(null)
const textInfo = ref(null)
const imagePreview = ref(null)

const fileIcon = computed(() => {
	if (!fileInfo.value) return '📁'

	const category = fileInfo.value.category
	const icons = {
		Image: '🖼️',
		Video: '🎬',
		Audio: '🎵',
		Document: '📄',
		Archive: '📦',
		Code: '💻',
		Data: '📊',
		Executable: '⚙️',
	}

	return icons[category] || '📁'
})

const typeClass = computed(() => {
	if (!fileInfo.value) return ''
	return fileInfo.value.mimeType === fileInfo.value.detectedType
		? 'match'
		: 'mismatch'
})

function handleDrop(e) {
	isDragging.value = false
	const files = e.dataTransfer.files
	if (files.length > 0) {
		analyzeFile(files[0])
	}
}

function handleFileSelect(e) {
	const files = e.target.files
	if (files.length > 0) {
		analyzeFile(files[0])
	}
}

async function analyzeFile(selectedFile) {
	file.value = selectedFile

	// Read first bytes for magic number detection
	const buffer = await readFirstBytes(selectedFile, 16)
	const magicBytes = bufferToHex(buffer)

	const detectedType = detectFileType(buffer, selectedFile.name)

	fileInfo.value = {
		name: selectedFile.name,
		size: selectedFile.size,
		sizeFormatted: formatFileSize(selectedFile.size),
		mimeType: selectedFile.type,
		extension: getExtension(selectedFile.name),
		lastModified: new Date(selectedFile.lastModified).toLocaleString(),
		magicBytes: magicBytes,
		detectedType: detectedType.mime,
		category: detectedType.category,
		description: detectedType.description,
		commonUses: detectedType.uses,
		isImage: detectedType.category === 'Image',
		isText:
			detectedType.category === 'Document' || detectedType.category === 'Code',
	}

	// Analyze image if it's an image
	if (fileInfo.value.isImage) {
		analyzeImage(selectedFile)
	}

	// Analyze text if it's a text file
	if (fileInfo.value.isText) {
		analyzeText(selectedFile)
	}
}

async function readFirstBytes(file, numBytes) {
	return new Promise(resolve => {
		const reader = new FileReader()
		reader.onload = e => {
			const buffer = new Uint8Array(e.target.result)
			resolve(buffer)
		}
		reader.readAsArrayBuffer(file.slice(0, numBytes))
	})
}

function bufferToHex(buffer) {
	return Array.from(buffer)
		.map(b => b.toString(16).padStart(2, '0').toUpperCase())
		.join(' ')
}

function detectFileType(buffer, filename) {
	const signatures = {
		// Images
		FFD8FF: {
			mime: 'image/jpeg',
			category: 'Image',
			description: 'JPEG image file',
			uses: 'Photography, web images',
		},
		'89504E47': {
			mime: 'image/png',
			category: 'Image',
			description: 'PNG image file',
			uses: 'Web graphics, screenshots',
		},
		47494638: {
			mime: 'image/gif',
			category: 'Image',
			description: 'GIF image file',
			uses: 'Animations, simple graphics',
		},
		'424D': {
			mime: 'image/bmp',
			category: 'Image',
			description: 'Bitmap image file',
			uses: 'Windows graphics',
		},
		'49492A00': {
			mime: 'image/tiff',
			category: 'Image',
			description: 'TIFF image file',
			uses: 'High-quality images',
		},

		// Documents
		25504446: {
			mime: 'application/pdf',
			category: 'Document',
			description: 'PDF document',
			uses: 'Documents, forms',
		},
		'504B0304': {
			mime: 'application/zip',
			category: 'Archive',
			description: 'ZIP archive or Office document',
			uses: 'Compressed files, Office documents',
		},
		D0CF11E0: {
			mime: 'application/msword',
			category: 'Document',
			description: 'Microsoft Office document',
			uses: 'Word, Excel, PowerPoint',
		},

		// Archives
		'1F8B': {
			mime: 'application/gzip',
			category: 'Archive',
			description: 'GZIP compressed file',
			uses: 'Compressed files',
		},
		526172: {
			mime: 'application/x-rar',
			category: 'Archive',
			description: 'RAR archive',
			uses: 'Compressed files',
		},
		'377ABCAF': {
			mime: 'application/x-7z-compressed',
			category: 'Archive',
			description: '7-Zip archive',
			uses: 'Compressed files',
		},

		// Video
		'000000': {
			mime: 'video/mp4',
			category: 'Video',
			description: 'MP4 video file',
			uses: 'Video streaming',
		},
		'464C56': {
			mime: 'video/x-flv',
			category: 'Video',
			description: 'Flash video',
			uses: 'Web video',
		},

		// Audio
		494433: {
			mime: 'audio/mpeg',
			category: 'Audio',
			description: 'MP3 audio file',
			uses: 'Music, podcasts',
		},
		'664C6143': {
			mime: 'audio/flac',
			category: 'Audio',
			description: 'FLAC audio file',
			uses: 'Lossless audio',
		},

		// Executables
		'4D5A': {
			mime: 'application/x-msdownload',
			category: 'Executable',
			description: 'Windows executable',
			uses: 'Windows programs',
		},
		'7F454C46': {
			mime: 'application/x-executable',
			category: 'Executable',
			description: 'Linux executable',
			uses: 'Linux programs',
		},
	}

	const hex = bufferToHex(buffer).replaceAll(' ', '')

	for (const [sig, info] of Object.entries(signatures)) {
		if (hex.startsWith(sig.replace(/\s/g, ''))) {
			return info
		}
	}

	// Fallback: detect by extension
	const ext = getExtension(filename).toLowerCase()
	const extMap = {
		txt: {
			mime: 'text/plain',
			category: 'Document',
			description: 'Plain text file',
			uses: 'Notes, configuration',
		},
		json: {
			mime: 'application/json',
			category: 'Data',
			description: 'JSON data file',
			uses: 'Data interchange',
		},
		xml: {
			mime: 'application/xml',
			category: 'Data',
			description: 'XML data file',
			uses: 'Data structure',
		},
		csv: {
			mime: 'text/csv',
			category: 'Data',
			description: 'CSV data file',
			uses: 'Spreadsheet data',
		},
		html: {
			mime: 'text/html',
			category: 'Code',
			description: 'HTML document',
			uses: 'Web pages',
		},
		css: {
			mime: 'text/css',
			category: 'Code',
			description: 'CSS stylesheet',
			uses: 'Web styling',
		},
		js: {
			mime: 'text/javascript',
			category: 'Code',
			description: 'JavaScript file',
			uses: 'Web programming',
		},
	}

	return (
		extMap[ext] || {
			mime: 'application/octet-stream',
			category: 'Unknown',
			description: 'Unknown file type',
			uses: 'N/A',
		}
	)
}

function analyzeImage(file) {
	const img = new Image()
	const url = URL.createObjectURL(file)

	img.onload = () => {
		imageInfo.value = {
			width: img.width,
			height: img.height,
			aspectRatio: (img.width / img.height).toFixed(2),
			totalPixels: (img.width * img.height).toLocaleString(),
		}
		imagePreview.value = url
	}

	img.src = url
}

async function analyzeText(file) {
	const text = await file.text()

	textInfo.value = {
		lines: text.split('\n').length,
		words: text.split(/\s+/).filter(w => w).length,
		characters: text.length,
		encoding: 'UTF-8', // Browser default
	}
}

function getExtension(filename) {
	const parts = filename.split('.')
	return parts.length > 1 ? parts[parts.length - 1] : ''
}

function formatFileSize(bytes) {
	if (bytes === 0) return '0 B'
	const k = 1024
	const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
	const i = Math.floor(Math.log(bytes) / Math.log(k))
	return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}

function clearFile() {
	file.value = null
	fileInfo.value = null
	imageInfo.value = null
	textInfo.value = null
	imagePreview.value = null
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

.file-preview {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 1rem;

	.file-icon-large {
		font-size: 4rem;
	}

	.file-name {
		font-weight: 600;
		text-align: center;
		margin: 0;
	}
}

.btn-sm {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
}

.info-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.5rem;
	}
}

.info-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
	gap: 1rem;
	margin-bottom: 2rem;
}

.info-card {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
		padding-bottom: 0.75rem;
		border-bottom: 1px solid var(--border);
	}
}

.info-item {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.75rem;
	font-size: 0.875rem;

	&:last-child {
		margin-bottom: 0;
	}

	span {
		color: var(--text-secondary);
	}

	strong {
		color: var(--text-primary);

		&.match {
			color: var(--success);
		}

		&.mismatch {
			color: var(--warning);
		}
	}

	code {
		font-size: 0.8125rem;
		padding: 0.25rem 0.5rem;
	}
}

.image-preview {
	margin-top: 1rem;

	img {
		max-width: 100%;
		border-radius: var(--radius-sm);
	}
}

.format-details {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	p {
		font-size: 0.875rem;
		line-height: 1.6;
		margin-bottom: 0.75rem;
	}

	.common-uses {
		font-size: 0.875rem;

		strong {
			color: var(--text-primary);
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
