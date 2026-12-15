<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📊 Character Frequency Counter</h1>
			<p>Analyze character and word frequency in text</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="input">Input Text</label>
				<textarea
					id="input"
					v-model="input"
					placeholder="Enter or paste your text here..."
					@input="analyze"
					spellcheck="false"
				></textarea>
			</div>

			<div class="options-row">
				<label class="option">
					<input
						type="checkbox"
						v-model="options.caseSensitive"
						@change="analyze"
					/>
					Case sensitive
				</label>
				<label class="option">
					<input
						type="checkbox"
						v-model="options.ignoreSpaces"
						@change="analyze"
					/>
					Ignore spaces
				</label>
				<label class="option">
					<input
						type="checkbox"
						v-model="options.ignoreNumbers"
						@change="analyze"
					/>
					Ignore numbers
				</label>
			</div>

			<div v-if="input" class="results-section">
				<div class="tabs">
					<button
						@click="activeTab = 'chars'"
						:class="{ active: activeTab === 'chars' }"
					>
						Characters
					</button>
					<button
						@click="activeTab = 'words'"
						:class="{ active: activeTab === 'words' }"
					>
						Words
					</button>
					<button
						@click="activeTab = 'chart'"
						:class="{ active: activeTab === 'chart' }"
					>
						Visual Chart
					</button>
				</div>

				<!-- Characters Tab -->
				<div v-if="activeTab === 'chars'" class="tab-content">
					<div class="stats-summary">
						<div class="stat-item">
							<span class="stat-value">{{ charStats.total }}</span>
							<span class="stat-label">Total Chars</span>
						</div>
						<div class="stat-item">
							<span class="stat-value">{{ charStats.unique }}</span>
							<span class="stat-label">Unique</span>
						</div>
						<div class="stat-item">
							<span class="stat-value">{{ charStats.letters }}</span>
							<span class="stat-label">Letters</span>
						</div>
						<div class="stat-item">
							<span class="stat-value">{{ charStats.digits }}</span>
							<span class="stat-label">Digits</span>
						</div>
					</div>

					<div class="frequency-table">
						<div class="table-header">
							<span>Character</span>
							<span>Count</span>
							<span>Percentage</span>
							<span>Visual</span>
						</div>
						<div
							v-for="item in charFrequency"
							:key="item.char"
							class="table-row"
						>
							<span class="char-display">
								{{ item.char === ' ' ? '␣' : item.char }}
							</span>
							<span class="count">{{ item.count }}</span>
							<span class="percentage">{{ item.percentage }}%</span>
							<div class="bar-container">
								<div
									class="bar"
									:style="{ width: item.percentage + '%' }"
								></div>
							</div>
						</div>
					</div>
				</div>

				<!-- Words Tab -->
				<div v-if="activeTab === 'words'" class="tab-content">
					<div class="stats-summary">
						<div class="stat-item">
							<span class="stat-value">{{ wordStats.total }}</span>
							<span class="stat-label">Total Words</span>
						</div>
						<div class="stat-item">
							<span class="stat-value">{{ wordStats.unique }}</span>
							<span class="stat-label">Unique</span>
						</div>
						<div class="stat-item">
							<span class="stat-value">{{ wordStats.avgLength }}</span>
							<span class="stat-label">Avg Length</span>
						</div>
					</div>

					<div class="frequency-table">
						<div class="table-header">
							<span>Word</span>
							<span>Count</span>
							<span>Percentage</span>
							<span>Visual</span>
						</div>
						<div
							v-for="item in wordFrequency.slice(0, 50)"
							:key="item.word"
							class="table-row"
						>
							<span class="word-display">{{ item.word }}</span>
							<span class="count">{{ item.count }}</span>
							<span class="percentage">{{ item.percentage }}%</span>
							<div class="bar-container">
								<div
									class="bar word-bar"
									:style="{ width: item.percentage + '%' }"
								></div>
							</div>
						</div>
					</div>
				</div>

				<!-- Chart Tab -->
				<div v-if="activeTab === 'chart'" class="tab-content">
					<div class="chart-container">
						<div
							v-for="item in charFrequency.slice(0, 26)"
							:key="item.char"
							class="chart-bar"
						>
							<div
								class="chart-bar-fill"
								:style="{ height: (item.count / maxCharCount) * 100 + '%' }"
								:title="`${item.char}: ${item.count}`"
							></div>
							<span class="chart-label">{{ item.char }}</span>
						</div>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All analysis happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import { graphemes } from '@/utils/unicode.js'
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const activeTab = ref('chars')

const options = ref({
	caseSensitive: false,
	ignoreSpaces: false,
	ignoreNumbers: false,
})

const charStats = computed(() => {
	const text = input.value
	const chars = graphemes(text)
	return {
		total: chars.length,
		unique: new Set(chars).size,
		letters: (text.match(/[a-zA-Z]/g) || []).length,
		digits: (text.match(/\d/g) || []).length,
	}
})

const wordStats = computed(() => {
	const words = input.value
		.trim()
		.split(/\s+/)
		.filter(w => w)
	const avgLength =
		words.length > 0
			? (words.reduce((sum, w) => sum + graphemes(w).length, 0) / words.length).toFixed(1)
			: 0

	return {
		total: words.length,
		unique: new Set(words.map(w => w.toLowerCase())).size,
		avgLength,
	}
})

const charFrequency = computed(() => {
	let text = input.value

	if (!options.value.caseSensitive) {
		text = text.toLowerCase()
	}

	if (options.value.ignoreSpaces) {
		text = text.replace(/\s/g, '')
	}

	if (options.value.ignoreNumbers) {
		text = text.replace(/\d/g, '')
	}

	const freq = {}
	const chars = graphemes(text)
	for (const char of chars) {
		freq[char] = (freq[char] || 0) + 1
	}

	const total = chars.length

	return Object.entries(freq)
		.map(([char, count]) => ({
			char,
			count,
			percentage: ((count / total) * 100).toFixed(1),
		}))
		.sort((a, b) => b.count - a.count)
})

const maxCharCount = computed(() => {
	if (charFrequency.value.length === 0) return 1
	return charFrequency.value[0].count
})

const wordFrequency = computed(() => {
	let text = input.value

	if (!options.value.caseSensitive) {
		text = text.toLowerCase()
	}

	const words = text.split(/\s+/).filter(w => w.length > 0)
	const freq = {}

	for (const word of words) {
		const cleanWord = word.replace(/[^\w]/g, '')
		if (cleanWord) {
			freq[cleanWord] = (freq[cleanWord] || 0) + 1
		}
	}

	const total = words.length

	return Object.entries(freq)
		.map(([word, count]) => ({
			word,
			count,
			percentage: ((count / total) * 100).toFixed(1),
		}))
		.sort((a, b) => b.count - a.count)
})

function analyze() {
	// Trigger reactive updates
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

.input-section {
	margin-bottom: 1rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 150px;
		font-size: 1rem;
		line-height: 1.6;
	}
}

.options-row {
	display: flex;
	gap: 1.5rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.option {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	font-size: 0.875rem;
	cursor: pointer;

	input {
		width: auto;
	}
}

.results-section {
	margin-bottom: 2rem;
}

.tabs {
	display: flex;
	gap: 0;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 0.25rem;
	margin-bottom: 1.5rem;

	button {
		flex: 1;
		padding: 0.75rem 1rem;
		font-size: 0.875rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);
		cursor: pointer;

		&.active {
			background: var(--accent);
			color: var(--on-accent);
		}

		&:hover:not(.active) {
			background: var(--bg-tertiary);
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
	}
}

.tab-content {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 1.5rem;
}

.stats-summary {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
	gap: 1rem;
	margin-bottom: 1.5rem;
	padding-bottom: 1.5rem;
	border-bottom: 1px solid var(--border);
}

.stat-item {
	text-align: center;

	.stat-value {
		display: block;
		font-size: 1.75rem;
		font-weight: 700;
		color: var(--accent);
	}

	.stat-label {
		font-size: 0.8125rem;
		color: var(--text-secondary);
	}
}

.frequency-table {
	max-height: 400px;
	overflow-y: auto;
}

.table-header {
	display: grid;
	grid-template-columns: 80px 80px 100px 1fr;
	gap: 1rem;
	padding: 0.75rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);
	font-size: 0.8125rem;
	font-weight: 600;
	color: var(--text-secondary);
	margin-bottom: 0.5rem;
}

.table-row {
	display: grid;
	grid-template-columns: 80px 80px 100px 1fr;
	gap: 1rem;
	padding: 0.5rem 0.75rem;
	border-bottom: 1px solid var(--border);
	font-size: 0.875rem;
	align-items: center;

	&:hover {
		background: var(--bg-tertiary);
	}
}

.char-display {
	font-family: 'JetBrains Mono', monospace;
	font-weight: 600;
	font-size: 1rem;
}

.word-display {
	font-weight: 500;
	overflow: hidden;
	text-overflow: ellipsis;
}

.count {
	font-weight: 600;
	color: var(--text-primary);
}

.percentage {
	color: var(--text-secondary);
}

.bar-container {
	height: 8px;
	background: var(--bg-tertiary);
	border-radius: 4px;
	overflow: hidden;
}

.bar {
	height: 100%;
	background: var(--accent);
	border-radius: 4px;
	transition: width 0.3s ease;

	&.word-bar {
		background: #f59e0b;
	}
}

.chart-container {
	display: flex;
	align-items: flex-end;
	justify-content: center;
	gap: 0.25rem;
	height: 200px;
	padding: 1rem 0;
}

.chart-bar {
	display: flex;
	flex-direction: column;
	align-items: center;
	flex: 1;
	max-width: 30px;
	height: 100%;

	.chart-bar-fill {
		width: 100%;
		background: var(--accent);
		border-radius: 4px 4px 0 0;
		min-height: 2px;
		transition: height 0.3s ease;
	}

	.chart-label {
		margin-top: 0.5rem;
		font-size: 0.75rem;
		font-weight: 600;
		color: var(--text-secondary);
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

@media (max-width: $mobile) {
	.table-header,
	.table-row {
		grid-template-columns: 60px 60px 70px 1fr;
		gap: 0.5rem;
		font-size: 0.8125rem;
	}
}
</style>
