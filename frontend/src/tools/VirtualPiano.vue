<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎹 Virtual Piano</h1>
			<p>Play music in your browser. Use your keyboard!</p>
		</header>

		<div class="tool-content">
			<div class="piano-wrapper">
				<div class="keys">
					<div
						v-for="note in notes"
						:key="note.key"
						class="key"
						:class="[note.type, { active: activeNotes.has(note.key) }]"
						@mousedown="play(note)"
						@mouseup="stop(note)"
						@mouseleave="stop(note)"
					>
						<span class="label">{{ note.key.toUpperCase() }}</span>
					</div>
				</div>
			</div>

			<div class="info-box">
				<h3>Controls</h3>
				<p>Press keys: <strong>A S D F G H J</strong> ...</p>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, onUnmounted, ref } from 'vue'

const activeNotes = ref(new Set())
const audioCtx = new (window.AudioContext || window.webkitAudioContext)()

const notes = [
	{ note: 'C4', freq: 261.63, type: 'white', key: 'a' },
	{ note: 'C#4', freq: 277.18, type: 'black', key: 'w' },
	{ note: 'D4', freq: 293.66, type: 'white', key: 's' },
	{ note: 'D#4', freq: 311.13, type: 'black', key: 'e' },
	{ note: 'E4', freq: 329.63, type: 'white', key: 'd' },
	{ note: 'F4', freq: 349.23, type: 'white', key: 'f' },
	{ note: 'F#4', freq: 369.99, type: 'black', key: 't' },
	{ note: 'G4', freq: 392.0, type: 'white', key: 'g' },
	{ note: 'G#4', freq: 415.3, type: 'black', key: 'y' },
	{ note: 'A4', freq: 440.0, type: 'white', key: 'h' },
	{ note: 'A#4', freq: 466.16, type: 'black', key: 'u' },
	{ note: 'B4', freq: 493.88, type: 'white', key: 'j' },
	{ note: 'C5', freq: 523.25, type: 'white', key: 'k' },
]

const oscillators = {}

function play(note) {
	if (activeNotes.value.has(note.key)) return

	const osc = audioCtx.createOscillator()
	const gain = audioCtx.createGain()

	osc.type = 'triangle'
	osc.frequency.setValueAtTime(note.freq, audioCtx.currentTime)

	gain.gain.setValueAtTime(0.2, audioCtx.currentTime)
	gain.gain.exponentialRampToValueAtTime(0.00001, audioCtx.currentTime + 1.5)

	osc.connect(gain)
	gain.connect(audioCtx.destination)

	osc.start()
	oscillators[note.key] = osc
	activeNotes.value.add(note.key)
}

function stop(note) {
	if (oscillators[note.key]) {
		// Let it fade out naturally via envelope
		activeNotes.value.delete(note.key)
		delete oscillators[note.key]
	}
}

function handleKeyDown(e) {
	const note = notes.find(n => n.key === e.key.toLowerCase())
	if (note) play(note)
}

function handleKeyUp(e) {
	const note = notes.find(n => n.key === e.key.toLowerCase())
	if (note) stop(note)
}

onMounted(() => {
	window.addEventListener('keydown', handleKeyDown)
	window.addEventListener('keyup', handleKeyUp)
})

onUnmounted(() => {
	window.removeEventListener('keydown', handleKeyDown)
	window.removeEventListener('keyup', handleKeyUp)
	audioCtx.close()
})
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

.piano-wrapper {
	display: flex;
	justify-content: center;
	background: #222;
	padding: 2rem;
	border-radius: 12px;
	margin-bottom: 2rem;
	border: 1px solid var(--border);
}

.keys {
	display: flex;
	position: relative;
	.key {
		display: flex;
		align-items: flex-end;
		justify-content: center;
		padding-bottom: 1rem;
		cursor: pointer;
		user-select: none;
		.label {
			font-size: 0.8rem;
			font-weight: 700;
			color: #374151;
		}

		&.white {
			width: 50px;
			height: 200px;
			background: white;
			border: 1px solid #ccc;
			border-radius: 0 0 4px 4px;
			z-index: 1;
			&.active {
				background: #eee;
				transform: translateY(2px);
				box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.2);
			}
		}

		&.black {
			width: 30px;
			height: 120px;
			background: black;
			margin-left: -15px;
			margin-right: -15px;
			z-index: 2;
			border-radius: 0 0 4px 4px;
			color: #f1f5f9;
			.label { color: inherit; }
			&.active {
				background: #333;
				transform: translateY(2px);
			}
		}
	}
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: 8px;
	text-align: center;
}

@media (max-width: $mobile) {
	.piano-wrapper {
		overflow-x: auto;
		justify-content: flex-start;
		padding: 1rem;
	}
}
</style>
