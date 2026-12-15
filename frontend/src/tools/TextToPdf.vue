<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📝 Text to PDF</h1>
			<p>Convert plain text to PDF with custom formatting</p>
		</header>

		<div class="tool-content">
			<div class="editor-section">
				<label for="text">Text Input</label>
				<textarea
					id="text"
					v-model="text"
					placeholder="Enter your text here..."
					spellcheck="false"
				></textarea>
			</div>

			<div class="settings-section">
				<h3>⚙️ PDF Settings</h3>
				<div class="settings-grid">
					<div class="setting-item">
						<label for="fontSize">Font Size</label>
						<input
							id="fontSize"
							type="number"
							v-model.number="settings.fontSize"
							min="8"
							max="24"
						/>
					</div>

					<div class="setting-item">
						<label for="lineHeight">Line Height</label>
						<input
							id="lineHeight"
							type="number"
							v-model.number="settings.lineHeight"
							min="1"
							max="3"
							step="0.1"
						/>
					</div>

					<div class="setting-item">
						<label for="pageSize">Page Size</label>
						<select id="pageSize" v-model="settings.pageSize">
							<option value="a4">A4</option>
							<option value="letter">Letter</option>
						</select>
					</div>

					<div class="setting-item">
						<label for="margin">Margin (mm)</label>
						<input
							id="margin"
							type="number"
							v-model.number="settings.margin"
							min="10"
							max="50"
						/>
					</div>

					<div class="setting-item checkbox">
						<label>
							<input type="checkbox" v-model="settings.addPageNumbers" />
							Add page numbers
						</label>
					</div>

					<div class="setting-item checkbox">
						<label>
							<input type="checkbox" v-model="settings.addTimestamp" />
							Add timestamp
						</label>
					</div>
				</div>
			</div>

			<div class="stats">
				<span class="stat">Lines: {{ lineCount }}</span>
				<span class="stat">Words: {{ wordCount }}</span>
				<span class="stat">Estimated pages: {{ estimatedPages }}</span>
			</div>

			<div class="actions">
				<button @click="generatePDF" :disabled="!text" class="btn">
					📥 Download PDF
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>PDF is generated in your browser. Your text never leaves your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import { ref, computed } from 'vue'
import jsPDF from 'jspdf'
import DonateButton from '@/components/DonateButton.vue'

const text = ref('')

const settings = ref({
	fontSize: 12,
	lineHeight: 1.5,
	pageSize: 'a4',
	margin: 20,
	addPageNumbers: true,
	addTimestamp: false,
})

const lineCount = computed(() => {
	return text.value ? text.value.split('\n').length : 0
})

const wordCount = computed(() => {
	return text.value ? text.value.split(/\s+/).filter(w => w).length : 0
})

const estimatedPages = computed(() => {
	const linesPerPage = Math.floor(
		(297 - settings.value.margin * 2) /
			(settings.value.fontSize * settings.value.lineHeight * 0.35),
	)
	return Math.ceil(lineCount.value / linesPerPage)
})

function generatePDF() {
	if (!text.value) return

	try {
		const pdf = new jsPDF({
			orientation: 'portrait',
			unit: 'mm',
			format: settings.value.pageSize,
		})

		const pageWidth = pdf.internal.pageSize.getWidth()
		const pageHeight = pdf.internal.pageSize.getHeight()
		const margin = settings.value.margin
		const fontSize = settings.value.fontSize
		const lineHeight = fontSize * settings.value.lineHeight * 0.35 // Convert to mm

		pdf.setFontSize(fontSize)

		const lines = text.value.split('\n')
		const maxWidth = pageWidth - margin * 2

		let yPosition = margin
		let pageNumber = 1

		lines.forEach((line, index) => {
			// Split long lines
			const wrappedLines = pdf.splitTextToSize(line || ' ', maxWidth)

			wrappedLines.forEach(wrappedLine => {
				// Check if we need a new page
				if (yPosition + lineHeight > pageHeight - margin - 10) {
					if (settings.value.addPageNumbers) {
						pdf.setFontSize(10)
						pdf.text(`Page ${pageNumber}`, pageWidth / 2, pageHeight - 10, {
							align: 'center',
						})
						pdf.setFontSize(fontSize)
					}

					pdf.addPage()
					yPosition = margin
					pageNumber++
				}

				pdf.text(wrappedLine, margin, yPosition)
				yPosition += lineHeight
			})
		})

		// Add page number to last page
		if (settings.value.addPageNumbers) {
			pdf.setFontSize(10)
			pdf.text(`Page ${pageNumber}`, pageWidth / 2, pageHeight - 10, {
				align: 'center',
			})
		}

		// Add timestamp to first page
		if (settings.value.addTimestamp) {
			pdf.setPage(1)
			pdf.setFontSize(8)
			pdf.setTextColor(128)
			const timestamp = new Date().toLocaleString()
			pdf.text(`Generated: ${timestamp}`, margin, pageHeight - 10)
			pdf.setTextColor(0)
		}

		pdf.save('text-document.pdf')
	} catch (err) {
		alert('Failed to generate PDF.')
	}
}

function clear() {
	text.value = ''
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
		min-height: 300px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.9375rem;
		line-height: 1.6;
	}
}

.settings-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;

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
	input[type='number'] {
		width: 100%;
	}

	&.checkbox {
		label {
			display: flex;
			align-items: center;
			gap: 0.5rem;
			cursor: pointer;
			margin: 0;

			input {
				width: auto;
			}
		}
	}
}

.stats {
	display: flex;
	gap: 2rem;
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 1.5rem;

	.stat {
		font-size: 0.875rem;
		color: var(--text-secondary);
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
