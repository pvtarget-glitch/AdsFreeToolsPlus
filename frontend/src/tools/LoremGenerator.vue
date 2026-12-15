<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📝 Lorem Ipsum Generator</h1>
			<p>Generate placeholder text for your designs</p>
		</header>

		<div class="tool-content">
			<div class="controls-section">
				<div class="controls-grid">
					<div class="control-group">
						<label>Type</label>
						<div class="btn-group">
							<button
								@click="type = 'paragraphs'"
								:class="{ active: type === 'paragraphs' }"
							>
								Paragraphs
							</button>
							<button
								@click="type = 'sentences'"
								:class="{ active: type === 'sentences' }"
							>
								Sentences
							</button>
							<button
								@click="type = 'words'"
								:class="{ active: type === 'words' }"
							>
								Words
							</button>
						</div>
					</div>

					<div class="control-group">
						<label>Count: {{ count }}</label>
						<input
							type="range"
							v-model.number="count"
							:min="1"
							:max="maxCount"
						/>
						<div class="range-labels">
							<span>1</span>
							<span>{{ maxCount }}</span>
						</div>
					</div>

					<div class="control-group checkboxes">
						<label class="checkbox-label">
							<input type="checkbox" v-model="startWithLorem" />
							Start with "Lorem ipsum..."
						</label>
						<label class="checkbox-label">
							<input type="checkbox" v-model="includeHtml" />
							Include HTML tags
						</label>
					</div>
				</div>

				<button @click="generate" class="btn btn-generate">
					🎲 Generate Lorem Ipsum
				</button>
			</div>

			<div v-if="output" class="output-section">
				<div class="output-header">
					<div class="stats">
						<span class="stat">{{ wordCount }} words</span>
						<span class="stat">{{ charCount }} characters</span>
					</div>
					<div class="output-actions">
						<button @click="copyOutput" class="btn">
							{{ copied ? '✓ Copied' : '📋 Copy' }}
						</button>
					</div>
				</div>

				<div v-if="includeHtml" class="output-box" v-html="output"></div>
				<div v-else class="output-box plain">{{ output }}</div>
			</div>

			<div v-if="copied" class="message success">
				✓ Text copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 About Lorem Ipsum</h3>
				<p>
					Lorem Ipsum is dummy text used in the printing and typesetting
					industry since the 1500s. It's designed to have a distribution of
					letters similar to English text, making it useful for previewing
					layouts without distracting content.
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>Text is generated locally in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, onMounted, ref } from 'vue'

const type = ref('paragraphs')
const count = ref(3)
const startWithLorem = ref(true)
const includeHtml = ref(false)
const output = ref('')
const copied = ref(false)

const maxCount = computed(() => {
	switch (type.value) {
		case 'paragraphs':
			return 20
		case 'sentences':
			return 50
		case 'words':
			return 500
		default:
			return 20
	}
})

const wordCount = computed(() => {
	return output.value
		.replace(/<[^>]*>/g, '')
		.split(/\s+/)
		.filter(w => w).length
})

const charCount = computed(() => {
	return output.value.replace(/<[^>]*>/g, '').length
})

const loremWords = [
	'lorem',
	'ipsum',
	'dolor',
	'sit',
	'amet',
	'consectetur',
	'adipiscing',
	'elit',
	'sed',
	'do',
	'eiusmod',
	'tempor',
	'incididunt',
	'ut',
	'labore',
	'et',
	'dolore',
	'magna',
	'aliqua',
	'enim',
	'ad',
	'minim',
	'veniam',
	'quis',
	'nostrud',
	'exercitation',
	'ullamco',
	'laboris',
	'nisi',
	'aliquip',
	'ex',
	'ea',
	'commodo',
	'consequat',
	'duis',
	'aute',
	'irure',
	'in',
	'reprehenderit',
	'voluptate',
	'velit',
	'esse',
	'cillum',
	'fugiat',
	'nulla',
	'pariatur',
	'excepteur',
	'sint',
	'occaecat',
	'cupidatat',
	'non',
	'proident',
	'sunt',
	'culpa',
	'qui',
	'officia',
	'deserunt',
	'mollit',
	'anim',
	'id',
	'est',
	'laborum',
	'perspiciatis',
	'unde',
	'omnis',
	'iste',
	'natus',
	'error',
	'voluptatem',
	'accusantium',
	'doloremque',
	'laudantium',
	'totam',
	'rem',
	'aperiam',
	'eaque',
	'ipsa',
	'quae',
	'ab',
	'illo',
	'inventore',
	'veritatis',
	'quasi',
	'architecto',
	'beatae',
	'vitae',
	'dicta',
	'explicabo',
	'nemo',
	'ipsam',
	'quia',
	'voluptas',
	'aspernatur',
	'aut',
	'odit',
	'fugit',
	'consequuntur',
	'magni',
	'dolores',
	'eos',
	'ratione',
	'sequi',
	'nesciunt',
]

const loremStart = 'Lorem ipsum dolor sit amet, consectetur adipiscing elit'

function getRandomWord() {
	return loremWords[Math.floor(Math.random() * loremWords.length)]
}

function generateSentence(minWords = 8, maxWords = 16) {
	const wordCount =
		Math.floor(Math.random() * (maxWords - minWords + 1)) + minWords
	let sentence = ''

	for (let i = 0; i < wordCount; i++) {
		sentence += getRandomWord()
		if (i < wordCount - 1) sentence += ' '
	}

	// Capitalize first letter and add period
	return sentence.charAt(0).toUpperCase() + sentence.slice(1) + '.'
}

function generateParagraph(minSentences = 4, maxSentences = 8) {
	const sentenceCount =
		Math.floor(Math.random() * (maxSentences - minSentences + 1)) + minSentences
	let paragraph = ''

	for (let i = 0; i < sentenceCount; i++) {
		paragraph += generateSentence()
		if (i < sentenceCount - 1) paragraph += ' '
	}

	return paragraph
}

function generate() {
	let result = ''

	if (type.value === 'paragraphs') {
		const paragraphs = []

		for (let i = 0; i < count.value; i++) {
			let para = generateParagraph()

			// Start first paragraph with Lorem ipsum if option is enabled
			if (i === 0 && startWithLorem.value) {
				para = loremStart + '. ' + para
			}

			paragraphs.push(para)
		}

		if (includeHtml.value) {
			result = paragraphs.map(p => `<p>${p}</p>`).join('\n')
		} else {
			result = paragraphs.join('\n\n')
		}
	} else if (type.value === 'sentences') {
		const sentences = []

		for (let i = 0; i < count.value; i++) {
			let sentence = generateSentence()

			if (i === 0 && startWithLorem.value) {
				sentence = loremStart + '.'
			}

			sentences.push(sentence)
		}

		result = sentences.join(' ')
	} else if (type.value === 'words') {
		const words = []

		if (startWithLorem.value) {
			words.push(...loremStart.split(' '))
		}

		while (words.length < count.value) {
			words.push(getRandomWord())
		}

		result = words.slice(0, count.value).join(' ')
	}

	output.value = result
}

async function copyOutput() {
	const textToCopy = output.value.replace(/<[^>]*>/g, '')

	try {
		await navigator.clipboard.writeText(textToCopy)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

onMounted(() => {
	generate()
})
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

.controls-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.controls-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1.5rem;
	margin-bottom: 1.5rem;
}

.control-group {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input[type='range'] {
		width: 100%;
		height: 6px;
		border-radius: 3px;
		background: var(--bg-tertiary);
		margin-bottom: 0.25rem;

		&::-webkit-slider-thumb {
			appearance: none;
			width: 18px;
			height: 18px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}

	&.checkboxes {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
	}
}

.range-labels {
	display: flex;
	justify-content: space-between;
	font-size: 0.75rem;
	color: var(--text-tertiary);
}

.checkbox-label {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	cursor: pointer;

	input {
		width: auto;
	}
}

.btn-group {
	display: flex;
	gap: 0;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	padding: 0.25rem;

	button {
		flex: 1;
		padding: 0.5rem 0.75rem;
		font-size: 0.8125rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);

		&.active {
			background: var(--bg-secondary);
			color: var(--accent);
			box-shadow: var(--shadow-sm);
		}

		&:hover:not(.active) {
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
	}
}

.btn-generate {
	width: 100%;
	font-size: 1rem;
}

.output-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.output-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
	padding-bottom: 1rem;
	border-bottom: 1px solid var(--border);
}

.stats {
	display: flex;
	gap: 1.5rem;

	.stat {
		font-size: 0.875rem;
		color: var(--text-secondary);
	}
}

.output-box {
	line-height: 1.8;
	max-height: 400px;
	overflow-y: auto;

	&.plain {
		white-space: pre-wrap;
	}

	:deep(p) {
		margin-bottom: 1rem;

		&:last-child {
			margin-bottom: 0;
		}
	}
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
		margin: 0;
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
