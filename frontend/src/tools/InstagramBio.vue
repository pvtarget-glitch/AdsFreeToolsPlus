<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📸 Instagram Bio Generator</h1>
			<p>Make your profile stand out with custom fonts</p>
		</header>

		<div class="tool-content">
			<div class="input-area">
				<textarea
					v-model="text"
					placeholder="Type your bio here..."
					maxlength="150"
				></textarea>
				<div class="char-count">{{ text.length }}/150</div>
			</div>

			<div class="fonts-list">
				<div
					v-for="(transform, name) in fonts"
					:key="name"
					class="font-card"
					@click="copy(transform(text))"
				>
					<div class="font-header">
						<span class="font-name">{{ name }}</span>
						<span class="copy-hint" v-if="copied === transform(text)"
							>Copied!</span
						>
					</div>
					<div class="font-preview">
						{{ transform(text) || 'Preview text' }}
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const text = ref('Hello World ✨')
const copied = ref(null)

const mapChars = (str, chars) => {
	const normal =
		'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
	return str
		.split('')
		.map(c => {
			const i = normal.indexOf(c)
			return i !== -1 ? chars[i] || c : c
		})
		.join('')
}

const fonts = {
	Bold: t =>
		mapChars(
			t,
			'𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗',
		),
	Italic: t =>
		mapChars(
			t,
			'𝘈𝐵𝘊𝘋𝘌𝘍𝘎𝘏𝘐𝘑𝘒𝘓𝘔𝘕𝘖𝘗𝘘𝘙𝘚𝘛𝘜𝘝𝘞𝘟𝘠𝘡𝘢𝘣𝘤𝘥𝘦𝘧𝘨𝘩𝘪𝘫𝘬𝘭𝘮𝘯𝘰𝘱𝘲𝘳𝘴𝘵𝘶𝘷𝘸𝘹𝘺𝘻0123456789',
		),
	Script: t =>
		mapChars(
			t,
			'𝓐𝓑𝓒𝐃𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃0123456789',
		),
	'Double Struck': t =>
		mapChars(
			t,
			'𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫𝟘𝟙𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗',
		),
	Monospace: t =>
		mapChars(
			t,
			'𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿',
		),
	Bubbles: t =>
		mapChars(
			t,
			'ⒶⒷⒸⒹⒺⒻⒼⒽⒾⒿⓀⓁⓂⓃⓄⓅⓆⓇⓈⓉⓊⓋⓌⓍⓎⓏⓐⓑⓒⓓⓔⓕⓖⓗⓘⓙⓚⓛⓜⓝⓞⓟⓠⓡⓢⓣⓤⓥⓦⓧⓨⓩ⓪①②③④⑤⑥⑦⑧⑨',
		),
	Square: t =>
		mapChars(
			t,
			'🅰🅱🅲🅳🅴🅵🅶🅷🅸🅹🅺🅻𝓿🅽🅾🅿𝐐🆁🆂𝆹𝅥𝅮🆄𝆹𝅥𝅮🆆🆇🆈🆉🅰🅱🅲🅳🅴🅵🅶🅷🅸🅹🅺🅻𝓿🅽🅾🅿𝐐🆁🆂𝆹𝅥𝅮🆄𝆹𝅥𝅮🆆🆇🆈🆉0123456789',
		),
	Gothic: t =>
		mapChars(
			t,
			'𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ𝔞𝔟𝔠𝔡𝔢𝔣𝔤𝔥𝔦𝔧𝔨𝔩𝔪𝔫𝔬𝔭𝔮𝔯𝔰𝔱𝔲𝔳𝔴𝔵𝔶𝔷0123456789',
		),
	Flip: t =>
		mapChars(
			t,
			'∀𐐒ƆDƎℲפHIſʞ˥WNOԀÒᴚS⊥∩ΛMX⅄Zɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz0123456789',
		),
}

function copy(text) {
	navigator.clipboard.writeText(text)
	copied.value = text
	setTimeout(() => (copied.value = null), 1500)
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

.input-area {
	margin-bottom: 2rem;
	textarea {
		width: 100%;
		height: 100px;
		padding: 1rem;
		font-size: 1.1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		&:focus {
			outline: none;
			border-color: var(--accent);
		}
	}
	.char-count {
		text-align: right;
		font-size: 0.8rem;
		color: var(--text-tertiary);
		margin-top: 0.5rem;
	}
}

.fonts-list {
	display: grid;
	gap: 1rem;
}

.font-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 1rem;
	cursor: pointer;
	transition: 0.2s;

	&:hover {
		border-color: var(--accent);
		transform: translateY(-2px);
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
	}
}

.font-header {
	display: flex;
	justify-content: space-between;
	margin-bottom: 0.5rem;
	.font-name {
		font-size: 0.8rem;
		color: var(--text-tertiary);
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	.copy-hint {
		color: var(--success);
		font-weight: 600;
		font-size: 0.8rem;
	}
}

.font-preview {
	font-size: 1.2rem;
	color: var(--text-primary);
	word-break: break-all;
}
</style>
