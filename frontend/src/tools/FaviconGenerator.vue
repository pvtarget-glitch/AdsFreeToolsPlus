<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎨 Favicon Generator</h1>
			<p>Create favicons for your website from any image</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<input
					type="file"
					@change="handleFile"
					accept="image/*"
					class="file-input"
					id="file-upload"
					hidden
				/>
				<label
					for="file-upload"
					class="drop-zone"
					:class="{ 'has-image': imgSrc }"
				>
					<div v-if="!imgSrc" class="placeholder">
						<span class="icon">📁</span>
						<p>Click to upload image</p>
					</div>
					<img v-else :src="imgSrc" class="preview-main" />
				</label>
			</div>

			<div v-if="imgSrc" class="preview-grid">
				<h3>Preview Sizes</h3>
				<div class="grid">
					<div class="preview-item" v-for="size in sizes" :key="size">
						<div class="img-wrapper">
							<img :src="imgSrc" :width="size" :height="size" />
						</div>
						<span>{{ size }}x{{ size }}</span>
					</div>
				</div>

				<div class="actions">
					<button @click="downloadAll" class="btn">
						📦 Download All (.zip)
					</button>
				</div>
			</div>

			<div class="info-box">
				<h3>Generated Sizes:</h3>
				<ul>
					<li>16x16 (Browser tabs)</li>
					<li>32x32 (Taskbar shortcuts)</li>
					<li>180x180 (Apple Touch Icon)</li>
					<li>192x192 (Android Chrome)</li>
					<li>512x512 (PWA Manifest)</li>
				</ul>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import JSZip from 'jszip'
import { ref } from 'vue'

const imgSrc = ref(null)
const sizes = [16, 32, 180, 192, 512]
let originalFile = null

function handleFile(e) {
	const file = e.target.files[0]
	if (!file) return
	originalFile = file
	imgSrc.value = URL.createObjectURL(file)
}

async function downloadAll() {
	const zip = new JSZip()
	const img = new Image()
	img.src = imgSrc.value

	await new Promise(resolve => (img.onload = resolve))

	for (const size of sizes) {
		const canvas = document.createElement('canvas')
		canvas.width = size
		canvas.height = size
		const ctx = canvas.getContext('2d')
		ctx.drawImage(img, 0, 0, size, size)

		const blob = await new Promise(resolve =>
			canvas.toBlob(resolve, 'image/png'),
		)
		const name = size === 16 ? 'favicon.ico' : `icon-${size}.png`
		zip.file(name, blob)
	}

	const content = await zip.generateAsync({ type: 'blob' })
	const link = document.createElement('a')
	link.href = URL.createObjectURL(content)
	link.download = 'favicons.zip'
	link.click()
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
	border: 2px dashed var(--border);
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	padding: 3rem;
	text-align: center;
	cursor: pointer;
	transition: all 0.2s;

	&:hover {
		border-color: var(--accent);
		background: var(--bg-tertiary);
	}

	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
	.preview-main {
		max-width: 200px;
		max-height: 200px;
		border-radius: 12px;
		box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
	}
}

.preview-grid {
	margin-top: 3rem;
	h3 {
		margin-bottom: 1.5rem;
		font-size: 1.2rem;
	}

	.grid {
		display: flex;
		flex-wrap: wrap;
		gap: 2rem;
		justify-content: center;
		margin-bottom: 2rem;
	}

	.preview-item {
		max-width: 100%;
		min-width: 0;
		img { max-width: 100%; height: auto; }
		text-align: center;
		.img-wrapper {
			background: var(--bg-secondary);
			padding: 1rem;
			border: 1px solid var(--border);
			border-radius: 12px;
			margin-bottom: 0.5rem;
			display: flex;
			align-items: center;
			justify-content: center;
		}
		span {
			font-size: 0.9rem;
			color: var(--text-secondary);
		}
	}
}

.actions {
	text-align: center;
}
.btn {
	padding: 1rem 2rem;
	font-size: 1.1rem;
	border-radius: 12px;
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	margin-top: 3rem;
	h3 {
		margin-bottom: 1rem;
		font-size: 1rem;
	}
	ul {
		padding-left: 1.5rem;
		li {
			margin-bottom: 0.5rem;
			font-size: 0.9rem;
			color: var(--text-secondary);
		}
	}
}
</style>
