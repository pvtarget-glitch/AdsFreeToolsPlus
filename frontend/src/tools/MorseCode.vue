<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📡 Morse Code Translator</h1>
			<p>Convert text to Morse code and vice versa</p>
		</header>

		<div class="tool-content">
			<div class="mode-switch">
				<button
					@click="mode = 'textToMorse'"
					:class="{ active: mode === 'textToMorse' }"
				>
					Text → Morse
				</button>
				<button
					@click="mode = 'morseToText'"
					:class="{ active: mode === 'morseToText' }"
				>
					Morse → Text
				</button>
			</div>

			<div class="editor-grid">
				<div class="editor-panel">
					<label>{{ mode === 'textToMorse' ? 'Text' : 'Morse Code' }}</label>
					<textarea
						v-model="input"
						:placeholder="
							mode === 'textToMorse'
								? 'Enter text...'
								: 'Enter morse code (use . and -, space between letters, / between words)'
						"
						@input="translate"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label>{{ mode === 'textToMorse' ? 'Morse Code' : 'Text' }}</label>
					<textarea
						:value="output"
						readonly
						spellcheck="false"
						:class="{ 'morse-output': mode === 'textToMorse' }"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="playMorse" :disabled="!output || isPlaying" class="btn">
					{{ isPlaying ? '🔊 Playing...' : '🔊 Play Sound' }}
				</button>
				<button
					@click="stopMorse"
					:disabled="!isPlaying"
					class="btn btn-outline"
				>
					⏹️ Stop
				</button>
				<button @click="copyOutput" :disabled="!output" class="btn btn-outline">
					{{ copied ? '✓ Copied' : '📋 Copy' }}
				</button>
				<button @click="swapMode" class="btn btn-outline">🔄 Swap</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div class="settings-section">
				<h3>⚙️ Sound Settings</h3>
				<div class="settings-grid">
					<div class="setting-item">
						<label>Speed: {{ speed }} WPM</label>
						<input type="range" v-model.number="speed" min="5" max="30" />
					</div>
					<div class="setting-item">
						<label>Frequency: {{ frequency }} Hz</label>
						<input
							type="range"
							v-model.number="frequency"
							min="400"
							max="1000"
							step="50"
						/>
					</div>
				</div>
			</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="reference-section">
				<h3>📚 Morse Code Reference</h3>
				<div class="reference-tabs">
					<button
						@click="referenceTab = 'letters'"
						:class="{ active: referenceTab === 'letters' }"
					>
						Letters
					</button>
					<button
						@click="referenceTab = 'numbers'"
						:class="{ active: referenceTab === 'numbers' }"
					>
						Numbers
					</button>
					<button
						@click="referenceTab = 'punctuation'"
						:class="{ active: referenceTab === 'punctuation' }"
					>
						Punctuation
					</button>
				</div>

				<div class="reference-grid">
					<div
						v-for="(morse, char) in currentReference"
						:key="char"
						class="reference-item"
					>
						<span class="ref-char">{{ char }}</span>
						<span class="ref-morse">{{ morse }}</span>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All translation happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const mode = ref('textToMorse')
const input = ref('')
const output = ref('')
const copied = ref(false)
const isPlaying = ref(false)
const referenceTab = ref('letters')
const speed = ref(15)
const frequency = ref(600)

let audioContext = null
let oscillator = null

const morseCode = {
	A: '.-',
	B: '-...',
	C: '-.-.',
	D: '-..',
	E: '.',
	F: '..-.',
	G: '--.',
	H: '....',
	I: '..',
	J: '.---',
	K: '-.-',
	L: '.-..',
	M: '--',
	N: '-.',
	O: '---',
	P: '.--.',
	Q: '--.-',
	R: '.-.',
	S: '...',
	T: '-',
	U: '..-',
	V: '...-',
	W: '.--',
	X: '-..-',
	Y: '-.--',
	Z: '--..',
	0: '-----',
	1: '.----',
	2: '..---',
	3: '...--',
	4: '....-',
	5: '.....',
	6: '-....',
	7: '--...',
	8: '---..',
	9: '----.',
	'.': '.-.-.-',
	',': '--..--',
	'?': '..--..',
	"'": '.----.',
	'!': '-.-.--',
	'/': '-..-.',
	'(': '-.--.',
	')': '-.--.-',
	'&': '.-...',
	':': '---...',
	';': '-.-.-.',
	'=': '-...-',
	'+': '.-.-.',
	'-': '-....-',
	_: '..--.-',
	'"': '.-..-.',
	$: '...-..-',
	'@': '.--.-.',
}

const reverseMorse = Object.fromEntries(
	Object.entries(morseCode).map(([k, v]) => [v, k]),
)

const letters = Object.fromEntries(
	Object.entries(morseCode).filter(([k]) => /[A-Z]/.test(k)),
)

const numbers = Object.fromEntries(
	Object.entries(morseCode).filter(([k]) => /[0-9]/.test(k)),
)

const punctuation = Object.fromEntries(
	Object.entries(morseCode).filter(([k]) => !/[A-Z0-9]/.test(k)),
)

const currentReference = computed(() => {
	switch (referenceTab.value) {
		case 'letters':
			return letters
		case 'numbers':
			return numbers
		case 'punctuation':
			return punctuation
		default:
			return letters
	}
})

function translate() {
	if (!input.value) {
		output.value = ''
		return
	}

	if (mode.value === 'textToMorse') {
		output.value = textToMorse(input.value)
	} else {
		output.value = morseToText(input.value)
	}
}

function textToMorse(text) {
	return text
		.toUpperCase()
		.split('')
		.map(char => {
			if (char === ' ') return '/'
			return morseCode[char] || ''
		})
		.filter(m => m)
		.join(' ')
}

function morseToText(morse) {
	return morse
		.split(' ')
		.map(code => {
			if (code === '/' || code === '') return ' '
			return reverseMorse[code] || '?'
		})
		.join('')
		.replace(/\s+/g, ' ')
		.trim()
}

function swapMode() {
	mode.value = mode.value === 'textToMorse' ? 'morseToText' : 'textToMorse'
	const temp = input.value
	input.value = output.value
	output.value = temp
}

async function playMorse() {
	if (!output.value || isPlaying.value) return

	const morseToPlay =
		mode.value === 'textToMorse' ? output.value : textToMorse(input.value)
	if (!morseToPlay) return

	isPlaying.value = true

	audioContext = new (window.AudioContext || window.webkitAudioContext)()

	const dotDuration = 1.2 / speed.value // seconds
	const dashDuration = dotDuration * 3
	const pauseDuration = dotDuration
	const letterPause = dotDuration * 3
	const wordPause = dotDuration * 7

	let currentTime = audioContext.currentTime

	for (const char of morseToPlay) {
		if (!isPlaying.value) break

		if (char === '.') {
			playTone(currentTime, dotDuration)
			currentTime += dotDuration + pauseDuration
		} else if (char === '-') {
			playTone(currentTime, dashDuration)
			currentTime += dashDuration + pauseDuration
		} else if (char === ' ') {
			currentTime += letterPause
		} else if (char === '/') {
			currentTime += wordPause
		}
	}

	// Wait for playback to finish
	const totalDuration = (currentTime - audioContext.currentTime) * 1000
	await new Promise(resolve => setTimeout(resolve, totalDuration))

	isPlaying.value = false
}

function playTone(startTime, duration) {
	const osc = audioContext.createOscillator()
	const gain = audioContext.createGain()

	osc.connect(gain)
	gain.connect(audioContext.destination)

	osc.frequency.value = frequency.value
	osc.type = 'sine'

	gain.gain.setValueAtTime(0, startTime)
	gain.gain.linearRampToValueAtTime(0.5, startTime + 0.01)
	gain.gain.setValueAtTime(0.5, startTime + duration - 0.01)
	gain.gain.linearRampToValueAtTime(0, startTime + duration)

	osc.start(startTime)
	osc.stop(startTime + duration)
}

function stopMorse() {
	isPlaying.value = false
	if (audioContext) {
		audioContext.close()
	}
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(output.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {}
}

function clear() {
	input.value = ''
	output.value = ''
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

.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 0.25rem;
	max-width: 320px;

	button {
		flex: 1;
		padding: 0.75rem 1rem;
		font-size: 0.875rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);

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
		min-height: 150px;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.9375rem;
		line-height: 1.6;

		&.morse-output {
			font-size: 1.25rem;
			letter-spacing: 0.15em;
		}
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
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
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1.5rem;
}

.setting-item {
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

		&::-webkit-slider-thumb {
			appearance: none;
			width: 18px;
			height: 18px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}
}

.reference-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.reference-tabs {
	display: flex;
	gap: 0.5rem;
	margin-bottom: 1rem;

	button {
		padding: 0.5rem 1rem;
		font-size: 0.875rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		color: var(--text-secondary);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}

		&:hover:not(.active) {
			border-color: var(--accent);
			transform: none;
			box-shadow: none;
		}
	}
}

.reference-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
	gap: 0.5rem;
}

.reference-item {
	display: flex;
	flex-direction: column;
	align-items: center;
	padding: 0.75rem 0.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-sm);

	.ref-char {
		font-size: 1.125rem;
		font-weight: 700;
		color: var(--text-primary);
		margin-bottom: 0.25rem;
	}

	.ref-morse {
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.8125rem;
		color: var(--accent);
		letter-spacing: 0.1em;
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
