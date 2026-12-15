<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎤 Audio Recorder</h1>
			<p>Record voice notes and download as MP3/WebM</p>
		</header>

		<div class="tool-content">
			<div class="recorder-box">
				<canvas
					ref="canvasRef"
					width="600"
					height="150"
					class="visualizer"
				></canvas>

				<div class="timer">{{ formatTime(duration) }}</div>

				<div class="controls">
					<button
						v-if="!isRecording"
						@click="startRecording"
						class="btn btn-record"
					>
						<span class="icon">●</span> Record
					</button>
					<button v-else @click="stopRecording" class="btn btn-stop">
						<span class="icon">■</span> Stop
					</button>
				</div>
			</div>

			<div v-if="audioUrl" class="result-section">
				<audio :src="audioUrl" controls class="audio-player"></audio>
				<div class="actions">
					<a :href="audioUrl" :download="fileName" class="btn btn-download"
						>Download Audio</a
					>
					<button @click="reset" class="btn btn-outline">New Recording</button>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>Audio is processed locally. No data is sent to any server.</span>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onUnmounted, ref } from 'vue'

const isRecording = ref(false)
const audioUrl = ref(null)
const duration = ref(0)
const fileName = ref('')
const canvasRef = ref(null)

let mediaRecorder = null
let audioChunks = []
let timerInterval = null
let audioContext = null
let analyser = null
let dataArray = null
let source = null
let animationId = null

async function startRecording() {
	try {
		const stream = await navigator.mediaDevices.getUserMedia({ audio: true })

		mediaRecorder = new MediaRecorder(stream)
		audioChunks = []

		mediaRecorder.ondataavailable = event => audioChunks.push(event.data)

		mediaRecorder.onstop = () => {
			const blob = new Blob(audioChunks, { type: 'audio/webm' })
			audioUrl.value = URL.createObjectURL(blob)
			fileName.value = `recording-${new Date().getTime()}.webm`
			stopVisualization()
			stream.getTracks().forEach(track => track.stop())
		}

		mediaRecorder.start()
		isRecording.value = true
		startTimer()
		startVisualization(stream)
	} catch (err) {
		alert('Microphone access denied or not available.')
	}
}

function stopRecording() {
	if (mediaRecorder && isRecording.value) {
		mediaRecorder.stop()
		isRecording.value = false
		stopTimer()
	}
}

function startTimer() {
	duration.value = 0
	timerInterval = setInterval(() => duration.value++, 1000)
}

function stopTimer() {
	clearInterval(timerInterval)
}

function startVisualization(stream) {
	audioContext = new (window.AudioContext || window.webkitAudioContext)()
	analyser = audioContext.createAnalyser()
	source = audioContext.createMediaStreamSource(stream)
	source.connect(analyser)

	analyser.fftSize = 2048
	const bufferLength = analyser.frequencyBinCount
	dataArray = new Uint8Array(bufferLength)

	draw()
}

function draw() {
	if (!isRecording.value) return
	animationId = requestAnimationFrame(draw)

	analyser.getByteTimeDomainData(dataArray)

	const canvas = canvasRef.value
	const ctx = canvas.getContext('2d')
	const width = canvas.width
	const height = canvas.height

	ctx.fillStyle = '#1a1a1a' // Match bg-tertiary
	ctx.fillRect(0, 0, width, height)

	ctx.lineWidth = 2
	ctx.strokeStyle = '#00FF88' // Match accent
	ctx.beginPath()

	const sliceWidth = (width * 1.0) / dataArray.length
	let x = 0

	for (let i = 0; i < dataArray.length; i++) {
		const v = dataArray[i] / 128.0
		const y = (v * height) / 2

		if (i === 0) ctx.moveTo(x, y)
		else ctx.lineTo(x, y)

		x += sliceWidth
	}

	ctx.lineTo(canvas.width, canvas.height / 2)
	ctx.stroke()
}

function stopVisualization() {
	cancelAnimationFrame(animationId)
	if (audioContext) audioContext.close()
}

function reset() {
	audioUrl.value = null
	duration.value = 0
}

function formatTime(sec) {
	const m = Math.floor(sec / 60)
		.toString()
		.padStart(2, '0')
	const s = (sec % 60).toString().padStart(2, '0')
	return `${m}:${s}`
}

onUnmounted(() => {
	if (isRecording.value) stopRecording()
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

.recorder-box {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	text-align: center;
	margin-bottom: 2rem;
}

.visualizer {
	width: 100%;
	height: 150px;
	background: var(--bg-tertiary);
	border-radius: 8px;
	margin-bottom: 1.5rem;
}

.timer {
	font-size: 3rem;
	font-weight: 700;
	font-family: monospace;
	margin-bottom: 1.5rem;
	color: var(--text-primary);
}

.controls {
	button {
		padding: 1rem 3rem;
		font-size: 1.2rem;
		border-radius: 50px;
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		border: none;
		cursor: pointer;
		transition: transform 0.1s;
		&:active {
			transform: scale(0.95);
		}
	}
	.btn-record {
		background: #b91c1c;
		color: #ffffff;
		&:hover {
			background: #b91c1c;
		}
	}
	.btn-stop {
		background: var(--text-primary);
		color: var(--bg-primary);
	}
}

.result-section {
	text-align: center;
	background: var(--bg-tertiary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	.audio-player {
		width: 100%;
		margin-bottom: 1.5rem;
	}
	.actions {
		display: flex;
		justify-content: center;
		gap: 1rem;
	}
	.btn-download {
		background: var(--accent);
		color: var(--on-accent);
		padding: 0.8rem 2rem;
		border-radius: 8px;
		text-decoration: none;
		font-weight: 600;
		&:hover {
			background: var(--success);
		}
	}
}

.privacy-note {
	background: var(--bg-secondary);
	padding: 1rem;
	border-radius: var(--radius-md);
	display: flex;
	gap: 0.5rem;
	font-size: 0.9rem;
	color: var(--text-secondary);
	align-items: center;
}

@media (max-width: $mobile) {
	.result-section .actions {
		flex-wrap: wrap;
	}
}
</style>
