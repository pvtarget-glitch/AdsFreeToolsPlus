<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🖼️ Images to PDF</h1>
			<p>Combine multiple images into a single PDF</p>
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
					<div class="drop-zone-content">
						<span class="icon">🖼️</span>
						<p>Drag & drop images here</p>
						<span class="or">or</span>
						<label for="file-input" class="btn"> Choose Images </label>
						<input
							id="file-input"
							type="file"
							accept="image/*"
							multiple
							@change="handleFileSelect"
							hidden
						/>
						<small>Supports: JPG, PNG, GIF, WebP</small>
					</div>
				</div>
			</div>

			<div v-if="images.length > 0" class="images-section">
				<div class="images-header">
					<h3>📷 Images ({{ images.length }})</h3>
					<button @click="clearImages" class="btn btn-sm btn-outline">
						Clear All
					</button>
				</div>

				<draggable v-model="images" class="images-grid" item-key="id">
					<template #item="{ element, index }">
						<div class="image-item">
							<img :src="element.url" :alt="`Image ${index + 1}`" />
							<div class="image-overlay">
								<span class="image-number">{{ index + 1 }}</span>
								<button @click="removeImage(index)" class="btn-remove">
									×
								</button>
							</div>
							<div class="image-info">
								<span>{{ element.name }}</span>
							</div>
						</div>
					</template>
				</draggable>

				<p class="drag-hint">💡 Drag images to reorder them</p>
			</div>

			<div v-if="images.length > 0" class="settings-section">
				<h3>⚙️ PDF Settings</h3>
				<div class="settings-grid">
					<div class="setting-item">
						<label for="pageSize">Page Size</label>
						<select id="pageSize" v-model="settings.pageSize">
							<option value="a4">A4</option>
							<option value="letter">Letter</option>
							<option value="fit">Fit to Image</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="orientation">Orientation</label>
						<select id="orientation" v-model="settings.orientation">
							<option value="portrait">Portrait</option>
							<option value="landscape">Landscape</option>
							<option value="auto">Auto</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="imagePerPage">Images per Page</label>
						<select id="imagePerPage" v-model.number="settings.imagesPerPage">
							<option :value="1">1 image per page</option>
							<option :value="2">2 images per page</option>
							<option :value="4">4 images per page</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="quality">Compression</label>
						<select id="quality" v-model="settings.quality">
							<option value="high">High Quality</option>
							<option value="medium">Medium</option>
							<option value="low">Low (smaller file)</option>
						</select>
					</div>
				</div>
			</div>

			<div v-if="images.length > 0" class="actions">
				<button @click="generatePDF" class="btn">
					📥 Download PDF ({{ images.length }}
					{{ images.length === 1 ? 'image' : 'images' }})
				</button>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All images are processed in your browser. They never leave your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import jsPDF from 'jspdf'
import { ref } from 'vue'
import draggable from 'vuedraggable'

const isDragging = ref(false)
const images = ref([])

const settings = ref({
	pageSize: 'a4',
	orientation: 'auto',
	imagesPerPage: 1,
	quality: 'high',
})

let imageIdCounter = 0

function handleDrop(e) {
	isDragging.value = false
	const files = Array.from(e.dataTransfer.files).filter(f =>
		f.type.startsWith('image/'),
	)
	addImages(files)
}

function handleFileSelect(e) {
	const files = Array.from(e.target.files)
	addImages(files)
	e.target.value = '' // Reset input
}

function addImages(files) {
	files.forEach(file => {
		const reader = new FileReader()
		reader.onload = e => {
			images.value.push({
				id: imageIdCounter++,
				name: file.name,
				url: e.target.result,
				file: file,
			})
		}
		reader.readAsDataURL(file)
	})
}

function removeImage(index) {
	images.value.splice(index, 1)
}

function clearImages() {
	images.value = []
}

async function generatePDF() {
	if (images.value.length === 0) return

	try {
		const qualityMap = {
			high: 0.95,
			medium: 0.7,
			low: 0.5,
		}

		const pdf = new jsPDF({
			orientation:
				settings.value.orientation === 'auto'
					? 'portrait'
					: settings.value.orientation,
			unit: 'mm',
			format:
				settings.value.pageSize === 'fit' ? 'a4' : settings.value.pageSize,
		})

		let isFirstPage = true

		for (
			let i = 0;
			i < images.value.length;
			i += settings.value.imagesPerPage
		) {
			if (!isFirstPage) {
				pdf.addPage()
			}
			isFirstPage = false

			const pageImages = images.value.slice(i, i + settings.value.imagesPerPage)

			if (settings.value.imagesPerPage === 1) {
				await addSingleImageToPage(pdf, pageImages[0])
			} else if (settings.value.imagesPerPage === 2) {
				await addTwoImagesToPage(pdf, pageImages)
			} else if (settings.value.imagesPerPage === 4) {
				await addFourImagesToPage(pdf, pageImages)
			}
		}

		pdf.save('images-combined.pdf')
	} catch (err) {
		alert('Failed to generate PDF.')
	}
}

async function addSingleImageToPage(pdf, image) {
	return new Promise(resolve => {
		const img = new Image()
		img.onload = () => {
			const pageWidth = pdf.internal.pageSize.getWidth()
			const pageHeight = pdf.internal.pageSize.getHeight()

			let orientation = settings.value.orientation
			if (orientation === 'auto') {
				orientation = img.width > img.height ? 'landscape' : 'portrait'
				pdf.internal.pageSize.orientation = orientation
			}

			const imgAspect = img.width / img.height
			const pageAspect = pageWidth / pageHeight

			let imgWidth, imgHeight, x, y

			if (imgAspect > pageAspect) {
				imgWidth = pageWidth
				imgHeight = pageWidth / imgAspect
				x = 0
				y = (pageHeight - imgHeight) / 2
			} else {
				imgHeight = pageHeight
				imgWidth = pageHeight * imgAspect
				x = (pageWidth - imgWidth) / 2
				y = 0
			}

			pdf.addImage(image.url, 'JPEG', x, y, imgWidth, imgHeight)
			resolve()
		}
		img.src = image.url
	})
}

async function addTwoImagesToPage(pdf, images) {
	const pageWidth = pdf.internal.pageSize.getWidth()
	const pageHeight = pdf.internal.pageSize.getHeight()
	const imgHeight = pageHeight / 2 - 5

	for (let i = 0; i < images.length; i++) {
		const img = images[i]
		const y = i * (pageHeight / 2) + 2.5

		await new Promise(resolve => {
			const image = new Image()
			image.onload = () => {
				const imgWidth = (image.width / image.height) * imgHeight
				const x = (pageWidth - imgWidth) / 2
				pdf.addImage(img.url, 'JPEG', x, y, imgWidth, imgHeight)
				resolve()
			}
			image.src = img.url
		})
	}
}

async function addFourImagesToPage(pdf, images) {
	const pageWidth = pdf.internal.pageSize.getWidth()
	const pageHeight = pdf.internal.pageSize.getHeight()
	const cellWidth = pageWidth / 2 - 5
	const cellHeight = pageHeight / 2 - 5

	const positions = [
		{ x: 2.5, y: 2.5 },
		{ x: pageWidth / 2 + 2.5, y: 2.5 },
		{ x: 2.5, y: pageHeight / 2 + 2.5 },
		{ x: pageWidth / 2 + 2.5, y: pageHeight / 2 + 2.5 },
	]

	for (let i = 0; i < images.length && i < 4; i++) {
		const img = images[i]
		const pos = positions[i]

		await new Promise(resolve => {
			const image = new Image()
			image.onload = () => {
				pdf.addImage(img.url, 'JPEG', pos.x, pos.y, cellWidth, cellHeight)
				resolve()
			}
			image.src = img.url
		})
	}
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

.images-section {
	margin-bottom: 2rem;
}

.images-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;

	h3 {
		font-size: 1rem;
		margin: 0;
	}
}

.btn-sm {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	color: var(--text-primary);
}

.images-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
	gap: 1rem;
	margin-bottom: 1rem;
}

.image-item {
	position: relative;
	aspect-ratio: 1;
	border-radius: var(--radius-md);
	overflow: hidden;
	background: var(--bg-tertiary);
	cursor: move;

	img {
		width: 100%;
		height: 100%;
		object-fit: cover;
	}

	&:hover .image-overlay {
		opacity: 1;
	}
}

.image-overlay {
	position: absolute;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	background: rgba(0, 0, 0, 0.5);
	display: flex;
	align-items: center;
	justify-content: center;
	opacity: 0;
	transition: opacity $transition-fast;
}

.image-number {
	position: absolute;
	top: 0.5rem;
	left: 0.5rem;
	background: var(--accent);
	color: var(--on-accent);
	width: 24px;
	height: 24px;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 0.75rem;
	font-weight: 600;
}

.btn-remove {
	position: absolute;
	top: 0.5rem;
	right: 0.5rem;
	width: 28px;
	height: 28px;
	padding: 0;
	background: var(--error);
	color: #ffffff;
	border: none;
	border-radius: 50%;
	font-size: 1.25rem;
	line-height: 1;
	cursor: pointer;

	&:hover {
		transform: scale(1.1);
		box-shadow: none;
	}
}

.image-info {
	position: absolute;
	bottom: 0;
	left: 0;
	right: 0;
	padding: 0.5rem;
	background: rgba(0, 0, 0, 0.7);
	font-size: 0.75rem;
	color: var(--text-secondary);
	white-space: nowrap;
	overflow: hidden;
	text-overflow: ellipsis;
}

.drag-hint {
	text-align: center;
	font-size: 0.875rem;
	color: var(--text-tertiary);
	margin: 0;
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
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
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
