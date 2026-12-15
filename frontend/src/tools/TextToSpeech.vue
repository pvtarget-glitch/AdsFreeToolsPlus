<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔊 Text to Speech</h1>
			<p>Convert text to speech using your browser</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="input">Text to Speak</label>
				<textarea
					id="input"
					v-model="text"
					placeholder="Enter text to be spoken..."
					spellcheck="false"
				></textarea>
				<div class="char-count">{{ text.length }} / 5000 characters</div>
			</div>

			<div class="settings-section">
				<h3>⚙️ Voice Settings</h3>

				<div class="settings-grid">
					<div class="setting-item">
						<label for="voice">Voice</label>
						<select id="voice" v-model="selectedVoice">
							<option v-for="voice in voices" :key="voice.name" :value="voice">
								{{ voice.name }} ({{ voice.lang }})
							</option>
						</select>
					</div>

					<div class="setting-item">
						<label>Rate: {{ rate.toFixed(1) }}x</label>
						<input
							type="range"
							v-model.number="rate"
							min="0.5"
							max="2"
							step="0.1"
						/>
					</div>

					<div class="setting-item">
						<label>Pitch: {{ pitch.toFixed(1) }}</label>
						<input
							type="range"
							v-model.number="pitch"
							min="0.5"
							max="2"
							step="0.1"
						/>
					</div>

					<div class="setting-item">
						<label>Volume: {{ Math.round(volume * 100) }}%</label>
						<input
							type="range"
							v-model.number="volume"
							min="0"
							max="1"
							step="0.1"
						/>
					</div>
				</div>
			</div>

			<div class="controls-section">
				<button
					@click="speak"
					:disabled="!text || isSpeaking"
					class="btn btn-large"
				>
					{{ isSpeaking ? '🔊 Speaking...' : '▶️ Speak' }}
				</button>

				<button @click="pause" :disabled="!isSpeaking" class="btn btn-outline">
					⏸️ Pause
				</button>

				<button @click="resume" :disabled="!isPaused" class="btn btn-outline">
					▶️ Resume
				</button>

				<button
					@click="stop"
					:disabled="!isSpeaking && !isPaused"
					class="btn btn-ghost"
				>
					⏹️ Stop
				</button>
			</div>

			<div v-if="isSpeaking || isPaused" class="status-indicator">
				<div class="status-icon" :class="{ paused: isPaused }">
					<span v-if="isSpeaking && !isPaused">🔊</span>
					<span v-else>⏸️</span>
				</div>
				<span>{{ isPaused ? 'Paused' : 'Speaking...' }}</span>
			</div>

			<div v-if="!speechSupported" class="warning-box">
				⚠️ Your browser doesn't support Speech Synthesis API. Please try a
				modern browser like Chrome, Firefox, or Edge.
			</div>

			<div class="info-box">
				<h3>📚 Tips</h3>
				<ul>
					<li>
						Different voices are available depending on your operating system
					</li>
					<li>Adjust rate for faster or slower speech</li>
					<li>Pitch changes the tone of the voice</li>
					<li>Some voices support different languages automatically</li>
				</ul>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Speech synthesis uses your browser's built-in engine. No data is sent
					to external servers.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, onUnmounted, ref } from 'vue'

const text = ref('')
const voices = ref([])
const selectedVoice = ref(null)
const rate = ref(1)
const pitch = ref(1)
const volume = ref(1)
const isSpeaking = ref(false)
const isPaused = ref(false)
const speechSupported = ref(true)

let utterance = null

onMounted(() => {
	if (!('speechSynthesis' in window)) {
		speechSupported.value = false
		return
	}

	// Load voices
	const loadVoices = () => {
		voices.value = speechSynthesis.getVoices()
		if (voices.value.length > 0 && !selectedVoice.value) {
			// Try to find an English voice by default
			selectedVoice.value =
				voices.value.find(v => v.lang.startsWith('en')) || voices.value[0]
		}
	}

	loadVoices()
	speechSynthesis.onvoiceschanged = loadVoices
})

onUnmounted(() => {
	stop()
})

function speak() {
	if (!text.value || !speechSupported.value) return

	// Stop any current speech
	speechSynthesis.cancel()

	utterance = new SpeechSynthesisUtterance(text.value)

	if (selectedVoice.value) {
		utterance.voice = selectedVoice.value
	}

	utterance.rate = rate.value
	utterance.pitch = pitch.value
	utterance.volume = volume.value

	utterance.onstart = () => {
		isSpeaking.value = true
		isPaused.value = false
	}

	utterance.onend = () => {
		isSpeaking.value = false
		isPaused.value = false
	}

	utterance.onerror = () => {
		isSpeaking.value = false
		isPaused.value = false
	}

	speechSynthesis.speak(utterance)
}

function pause() {
	speechSynthesis.pause()
	isPaused.value = true
}

function resume() {
	speechSynthesis.resume()
	isPaused.value = false
}

function stop() {
	speechSynthesis.cancel()
	isSpeaking.value = false
	isPaused.value = false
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
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 200px;
		font-size: 1rem;
		line-height: 1.6;
	}

	.char-count {
		text-align: right;
		font-size: 0.8125rem;
		color: var(--text-tertiary);
		margin-top: 0.5rem;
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

	select {
		width: 100%;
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

.controls-section {
	display: flex;
	gap: 1rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.btn-large {
	padding: 1rem 2rem;
	font-size: 1.125rem;
}

.status-indicator {
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 0.75rem;
	padding: 1rem;
	background: var(--accent-light);
	border: 1px solid var(--accent);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	.status-icon {
		font-size: 1.5rem;
		animation: pulse 1s infinite;

		&.paused {
			animation: none;
		}
	}

	span {
		font-weight: 500;
		color: var(--accent);
	}
}

@keyframes pulse {
	0%,
	100% {
		opacity: 1;
	}
	50% {
		opacity: 0.5;
	}
}

.warning-box {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
}

.info-box {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	ul {
		margin: 0;
		padding-left: 1.5rem;

		li {
			font-size: 0.875rem;
			margin: 0.25rem 0;
			color: var(--text-secondary);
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
