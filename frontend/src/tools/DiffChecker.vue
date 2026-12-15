<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔍 Text Diff Checker</h1>
			<p>Compare two texts and highlight the differences</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="original">Original Text</label>
					<textarea
						id="original"
						v-model="original"
						placeholder="Paste original text here..."
						@input="compare"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="modified">Modified Text</label>
					<textarea
						id="modified"
						v-model="modified"
						placeholder="Paste modified text here..."
						@input="compare"
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="compare" class="btn">🔍 Compare</button>
				<button @click="swapTexts" class="btn btn-outline">↔️ Swap</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="hasDiff" class="diff-stats">
				<span class="stat additions">+{{ stats.additions }} additions</span>
				<span class="stat deletions">-{{ stats.deletions }} deletions</span>
				<span class="stat unchanged">{{ stats.unchanged }} unchanged</span>
			</div>

			<div v-if="hasDiff" class="diff-output">
				<div class="diff-header">
					<h3>📊 Differences</h3>
					<div class="diff-legend">
						<span class="legend-item addition">Added</span>
						<span class="legend-item deletion">Removed</span>
					</div>
				</div>

				<div class="diff-content">
					<div
						v-for="(line, index) in diffLines"
						:key="index"
						class="diff-line"
						:class="line.type"
					>
						<span class="line-number">{{ line.lineNum }}</span>
						<span class="line-prefix">{{ line.prefix }}</span>
						<span class="line-content">{{ line.content }}</span>
					</div>
				</div>
			</div>

			<div v-else-if="original && modified" class="no-diff">
				✅ Texts are identical
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All comparisons happen locally. Your texts are never uploaded.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const original = ref('')
const modified = ref('')
const diffLines = ref([])

const hasDiff = computed(() => diffLines.value.length > 0)

const stats = computed(() => {
	return {
		additions: diffLines.value.filter(l => l.type === 'addition').length,
		deletions: diffLines.value.filter(l => l.type === 'deletion').length,
		unchanged: diffLines.value.filter(l => l.type === 'unchanged').length,
	}
})

function compare() {
	if (!original.value || !modified.value) {
		diffLines.value = []
		return
	}

	const originalLines = original.value.split('\n')
	const modifiedLines = modified.value.split('\n')

	// Simple line-by-line diff
	const result = []
	const maxLines = Math.max(originalLines.length, modifiedLines.length)

	let origIndex = 0
	let modIndex = 0
	let lineNum = 0

	while (origIndex < originalLines.length || modIndex < modifiedLines.length) {
		lineNum++
		const origLine = originalLines[origIndex]
		const modLine = modifiedLines[modIndex]

		if (origLine === modLine) {
			result.push({
				type: 'unchanged',
				content: origLine || '',
				prefix: ' ',
				lineNum,
			})
			origIndex++
			modIndex++
		} else if (origLine !== undefined && modLine !== undefined) {
			// Both lines exist but different
			result.push({
				type: 'deletion',
				content: origLine,
				prefix: '-',
				lineNum: lineNum,
			})
			result.push({
				type: 'addition',
				content: modLine,
				prefix: '+',
				lineNum: '',
			})
			origIndex++
			modIndex++
		} else if (origLine === undefined) {
			// Only modified has this line (addition)
			result.push({
				type: 'addition',
				content: modLine,
				prefix: '+',
				lineNum,
			})
			modIndex++
		} else {
			// Only original has this line (deletion)
			result.push({
				type: 'deletion',
				content: origLine,
				prefix: '-',
				lineNum,
			})
			origIndex++
		}
	}

	diffLines.value = result
}

function swapTexts() {
	const temp = original.value
	original.value = modified.value
	modified.value = temp
	compare()
}

function clear() {
	original.value = ''
	modified.value = ''
	diffLines.value = []
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1100px;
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

.editor-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;
	margin-bottom: 1.5rem;

	@media (max-width: $tablet) {
		grid-template-columns: 1fr;
	}
}

.editor-panel {
	display: flex;
	flex-direction: column;

	label {
		margin-bottom: 0.5rem;
	}

	textarea {
		flex: 1;
		min-height: 250px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 1.5rem;
	flex-wrap: wrap;
}

.diff-stats {
	display: flex;
	gap: 1.5rem;
	margin-bottom: 1.5rem;
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);

	.stat {
		font-size: 0.875rem;
		font-weight: 600;

		&.additions {
			color: var(--success);
		}
		&.deletions {
			color: var(--error);
		}
		&.unchanged {
			color: var(--text-secondary);
		}
	}
}

.diff-output {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	overflow: hidden;
	margin-bottom: 2rem;
}

.diff-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 1rem 1.25rem;
	border-bottom: 1px solid var(--border);

	h3 {
		font-size: 1rem;
		margin: 0;
	}
}

.diff-legend {
	display: flex;
	gap: 1rem;

	.legend-item {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		font-size: 0.8125rem;

		&::before {
			content: '';
			width: 12px;
			height: 12px;
			border-radius: 2px;
		}

		&.addition::before {
			background: rgba(34, 197, 94, 0.2);
			border: 1px solid #22c55e;
		}

		&.deletion::before {
			background: rgba(239, 68, 68, 0.2);
			border: 1px solid #ef4444;
		}
	}
}

.diff-content {
	max-height: 500px;
	overflow-y: auto;
}

.diff-line {
	display: flex;
	font-family: 'JetBrains Mono', 'Fira Code', monospace;
	font-size: 0.8125rem;
	line-height: 1.6;

	&.addition {
		background: rgba(34, 197, 94, 0.1);

		.line-prefix {
			color: #22c55e;
		}
	}

	&.deletion {
		background: rgba(239, 68, 68, 0.1);

		.line-prefix {
			color: #ef4444;
		}
	}

	&.unchanged {
		.line-prefix {
			color: var(--text-tertiary);
		}
	}
}

.line-number {
	min-width: 50px;
	padding: 0 0.75rem;
	text-align: right;
	color: var(--text-tertiary);
	background: var(--bg-tertiary);
	user-select: none;
}

.line-prefix {
	width: 24px;
	padding: 0 0.5rem;
	text-align: center;
	font-weight: 600;
	user-select: none;
}

.line-content {
	flex: 1;
	padding: 0 0.75rem;
	white-space: pre-wrap;
	word-break: break-word;
}

.no-diff {
	padding: 2rem;
	text-align: center;
	font-size: 1.125rem;
	color: var(--success);
	background: var(--bg-secondary);
	border: 1px solid var(--success);
	border-radius: var(--radius-lg);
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
