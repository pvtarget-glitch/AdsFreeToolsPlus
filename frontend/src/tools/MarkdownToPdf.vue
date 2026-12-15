<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📄 Markdown to PDF</h1>
			<p>Convert Markdown documents to PDF files</p>
		</header>

		<div class="tool-content">
			<div class="editor-section">
				<label for="markdown">Markdown Input</label>
				<textarea
					id="markdown"
					v-model="markdown"
					placeholder="# My Document&#10;&#10;This is **bold** text."
					spellcheck="false"
				></textarea>
			</div>

			<div class="preview-section">
				<h3>📱 Preview</h3>
				<div class="preview-box" ref="previewRef" v-html="htmlPreview"></div>
			</div>

			<div class="settings-section">
				<h3>⚙️ PDF Settings</h3>
				<div class="settings-grid">
					<div class="setting-item">
						<label for="pageSize">Page Size</label>
						<select id="pageSize" v-model="settings.pageSize">
							<option value="a4">A4</option>
							<option value="letter">Letter</option>
							<option value="a5">A5</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="orientation">Orientation</label>
						<select id="orientation" v-model="settings.orientation">
							<option value="portrait">Portrait</option>
							<option value="landscape">Landscape</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="margin">Margin (mm)</label>
						<input
							id="margin"
							type="number"
							v-model.number="settings.margin"
							min="0"
							max="50"
						/>
					</div>
				</div>
			</div>

			<div class="actions">
				<button @click="generatePDF" :disabled="!markdown" class="btn">
					📥 Download PDF
				</button>
				<button @click="loadExample" class="btn btn-outline">
					📝 Load Example
				</button>
			</div>

			<div class="warning-box">
				<strong>⚠️ Note:</strong> This is a basic converter using browser
				rendering. Complex layouts may not be perfect. For production documents,
				consider desktop tools.
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>PDF is generated in your browser. Your content never leaves your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import { computed, ref } from 'vue'

const markdown = ref('')
const previewRef = ref(null)

const settings = ref({
	pageSize: 'a4',
	orientation: 'portrait',
	margin: 20,
})

const htmlPreview = computed(() => {
	if (!markdown.value) return ''
	return DOMPurify.sanitize(marked(markdown.value), {
		USE_PROFILES: { html: true },
		FORBID_TAGS: ['style', 'img', 'video', 'audio', 'source', 'link', 'form'],
		FORBID_ATTR: ['style', 'srcset'],
	})
})

async function generatePDF() {
	if (!previewRef.value || !markdown.value) return

	try {
		// Page dimensions in mm
		const pageSizes = {
			a4: { width: 210, height: 297 },
			letter: { width: 216, height: 279 },
			a5: { width: 148, height: 210 },
		}

		const pageSize = pageSizes[settings.value.pageSize]
		const orientation = settings.value.orientation
		const margin = settings.value.margin

		// Create PDF
		const pdf = new jsPDF({
			orientation: orientation,
			unit: 'mm',
			format: settings.value.pageSize,
		})

		// Convert preview to canvas
		const canvas = await html2canvas(previewRef.value, {
			scale: 2,
			useCORS: true,
			logging: false,
			backgroundColor: '#ffffff',
		})

		const imgData = canvas.toDataURL('image/png')
		const contentWidth =
			orientation === 'portrait'
				? pageSize.width - margin * 2
				: pageSize.height - margin * 2
		const contentHeight =
			orientation === 'portrait'
				? pageSize.height - margin * 2
				: pageSize.width - margin * 2

		const imgWidth = contentWidth
		const imgHeight = (canvas.height * imgWidth) / canvas.width

		let heightLeft = imgHeight
		let position = margin

		// Add first page
		pdf.addImage(imgData, 'PNG', margin, position, imgWidth, imgHeight)
		heightLeft -= contentHeight

		// Add additional pages if needed
		while (heightLeft > 0) {
			position = heightLeft - imgHeight + margin
			pdf.addPage()
			pdf.addImage(imgData, 'PNG', margin, position, imgWidth, imgHeight)
			heightLeft -= contentHeight
		}

		pdf.save('markdown-document.pdf')
	} catch (err) {
		alert('Failed to generate PDF. Try simpler content.')
	}
}

function loadExample() {
	markdown.value = `# Sample Document

This is a sample Markdown document that will be converted to PDF.

## Features

- **Bold text**
- *Italic text*
- [Links](https://example.com)
- \`Code snippets\`

## Code Block

\`\`\`javascript
function hello() {
  console.log("Hello, World!");
}
\`\`\`

## Lists

1. First item
2. Second item
3. Third item

---

Generated with AdsFreeTools 🛡️`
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

.editor-section {
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 200px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.preview-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.preview-box {
	padding: 2rem;
	background: white;
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	min-height: 200px;
	color: #000;

	:deep(h1),
	:deep(h2),
	:deep(h3) {
		margin-top: 1.5rem;
		margin-bottom: 0.75rem;
		color: #000;

		&:first-child {
			margin-top: 0;
		}
	}

	:deep(p) {
		margin-bottom: 1rem;
		line-height: 1.6;
	}

	:deep(code) {
		background: #f5f5f5;
		padding: 0.2em 0.4em;
		border-radius: 3px;
		font-family: 'Courier New', monospace;
	}

	:deep(pre) {
		background: #f5f5f5;
		padding: 1rem;
		border-radius: 6px;
		overflow-x: auto;
		margin: 1rem 0;

		code {
			background: none;
			padding: 0;
		}
	}

	:deep(ul),
	:deep(ol) {
		margin: 1rem 0;
		padding-left: 2rem;
	}

	:deep(hr) {
		margin: 1.5rem 0;
		border: none;
		border-top: 1px solid #ddd;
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
	grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
	gap: 1.25rem;
}

.setting-item {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	select,
	input {
		width: 100%;
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.warning-box {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	font-size: 0.875rem;
	line-height: 1.6;
	margin-bottom: 2rem;

	strong {
		color: var(--error);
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
