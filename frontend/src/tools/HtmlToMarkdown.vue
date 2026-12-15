<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📄 HTML to Markdown</h1>
			<p>Convert HTML code to clean Markdown syntax</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">HTML Input</label>
					<textarea
						id="input"
						v-model="html"
						placeholder="<h1>Hello World</h1>
<p>This is a <strong>bold</strong> paragraph.</p>"
						@input="convert"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="output">Markdown Output</label>
					<textarea
						id="output"
						:value="markdown"
						readonly
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="options-section">
				<h3>⚙️ Options</h3>
				<div class="options-grid">
					<label class="option">
						<input
							type="checkbox"
							v-model="options.headingStyle"
							:true-value="'atx'"
							:false-value="'setext'"
						/>
						Use ATX headings (# style)
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.bulletListMarker"
							:true-value="'-'"
							:false-value="'*'"
						/>
						Use dash (-) for lists
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.codeBlockStyle"
							:true-value="'fenced'"
							:false-value="'indented'"
						/>
						Use fenced code blocks
					</label>
					<label class="option">
						<input
							type="checkbox"
							v-model="options.emDelimiter"
							:true-value="'_'"
							:false-value="'*'"
						/>
						Use underscore for emphasis
					</label>
				</div>
			</div>

			<div class="actions">
				<button @click="convert" class="btn">🔄 Convert</button>
				<button
					@click="copyMarkdown"
					:disabled="!markdown"
					class="btn btn-outline"
				>
					{{ copied ? '✓ Copied' : '📋 Copy Markdown' }}
				</button>
				<button
					@click="downloadMarkdown"
					:disabled="!markdown"
					class="btn btn-outline"
				>
					💾 Download .md
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="copied" class="message success">
				✓ Markdown copied to clipboard
			</div>

			<div class="examples-section">
				<h3>📚 Examples</h3>
				<div class="examples-grid">
					<button @click="loadExample('basic')" class="example-btn">
						Basic HTML
					</button>
					<button @click="loadExample('list')" class="example-btn">
						Lists
					</button>
					<button @click="loadExample('table')" class="example-btn">
						Table
					</button>
					<button @click="loadExample('code')" class="example-btn">
						Code Block
					</button>
					<button @click="loadExample('complex')" class="example-btn">
						Complex
					</button>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All conversion happens in your browser. Your HTML never leaves your
					device.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import TurndownService from 'turndown'
import { gfm } from 'turndown-plugin-gfm'
import { ref, watch } from 'vue'

const html = ref('')
const markdown = ref('')
const copied = ref(false)

const options = ref({
	headingStyle: 'atx',
	bulletListMarker: '-',
	codeBlockStyle: 'fenced',
	emDelimiter: '*',
})

// Создаём TurndownService с плагином GFM (GitHub Flavored Markdown)
function createTurndownService() {
	const turndownService = new TurndownService({
		headingStyle: options.value.headingStyle,
		bulletListMarker: options.value.bulletListMarker,
		codeBlockStyle: options.value.codeBlockStyle,
		emDelimiter: options.value.emDelimiter,
		strongDelimiter: '**',
		linkStyle: 'inlined',
		preformattedCode: true,
	})

	// Добавляем поддержку GFM (таблицы, strikethrough, task lists)
	turndownService.use(gfm)

	// Кастомное правило для сохранения переносов строк
	turndownService.addRule('lineBreaks', {
		filter: 'br',
		replacement: function () {
			return '  \n'
		},
	})

	// Улучшенная обработка code блоков
	turndownService.addRule('codeBlocks', {
		filter: function (node) {
			return node.nodeName === 'PRE' && node.querySelector('code')
		},
		replacement: function (content, node) {
			const code = node.querySelector('code')
			const className = code.getAttribute('class') || ''
			const language =
				className.replace('language-', '').replace('lang-', '') || ''
			const codeContent = code.textContent || ''

			return '\n```' + language + '\n' + codeContent.trim() + '\n```\n'
		},
	})

	return turndownService
}

function convert() {
	if (!html.value.trim()) {
		markdown.value = ''
		return
	}

	try {
		const turndownService = createTurndownService()
		markdown.value = turndownService.turndown(html.value)
	} catch (e) {
		markdown.value = '// Error converting HTML: ' + e.message
	}
}

// Watch for options changes
watch(
	options,
	() => {
		convert()
	},
	{ deep: true },
)

async function copyMarkdown() {
	try {
		await navigator.clipboard.writeText(markdown.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function downloadMarkdown() {
	const blob = new Blob([markdown.value], { type: 'text/markdown' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = 'converted.md'
	a.click()
	URL.revokeObjectURL(url)
}

function clear() {
	html.value = ''
	markdown.value = ''
}

const examples = {
	basic: `<h1>Welcome to AdsFreeTools</h1>
<p>This is a <strong>bold</strong> and <em>italic</em> text.</p>
<p>Here is a <a href="https://example.com">link</a>.</p>
<h2>Features</h2>
<p>Our tools are <strong>fast</strong>, <em>free</em>, and <del>expensive</del> privacy-focused.</p>`,

	list: `<h2>Shopping List</h2>
<ul>
  <li>Apples</li>
  <li>Oranges</li>
  <li>Bananas</li>
</ul>
<h2>Steps</h2>
<ol>
  <li>First step</li>
  <li>Second step</li>
  <li>Third step</li>
</ol>
<h2>Task List</h2>
<ul>
  <li><input type="checkbox" checked> Completed task</li>
  <li><input type="checkbox"> Pending task</li>
</ul>`,

	table: `<h2>Product Comparison</h2>
<table>
  <thead>
    <tr>
      <th>Product</th>
      <th>Price</th>
      <th>Rating</th>
      <th>In Stock</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Product A</td>
      <td>$29.99</td>
      <td>⭐⭐⭐⭐⭐</td>
      <td>Yes</td>
    </tr>
    <tr>
      <td>Product B</td>
      <td>$19.99</td>
      <td>⭐⭐⭐⭐</td>
      <td>No</td>
    </tr>
    <tr>
      <td>Product C</td>
      <td>$39.99</td>
      <td>⭐⭐⭐</td>
      <td>Yes</td>
    </tr>
  </tbody>
</table>
<p>Table above shows the product comparison.</p>`,

	code: `<h2>Code Example</h2>
<p>Here is some inline <code>code</code>.</p>
<pre><code class="language-javascript">function hello() {
  console.log("Hello, World!");
  return true;
}

hello();</code></pre>
<p>And here is Python code:</p>
<pre><code class="language-python">def greet(name):
    print(f"Hello, {name}!")
    
greet("World")</code></pre>
<p>That's all!</p>`,

	complex: `<article>
  <h1>Complete Article Example</h1>
  <p>This is a <strong>comprehensive</strong> example with <em>multiple</em> elements.</p>
  
  <h2>Introduction</h2>
  <p>Welcome to this <a href="https://example.com">amazing article</a>. It contains:</p>
  <ul>
    <li>Text formatting</li>
    <li>Lists and tables</li>
    <li>Code blocks</li>
    <li>And more!</li>
  </ul>
  
  <h2>Data Table</h2>
  <table>
    <thead>
      <tr>
        <th>Name</th>
        <th>Role</th>
        <th>Experience</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>John Doe</td>
        <td>Developer</td>
        <td>5 years</td>
      </tr>
      <tr>
        <td>Jane Smith</td>
        <td>Designer</td>
        <td>3 years</td>
      </tr>
    </tbody>
  </table>
  
  <h2>Code Sample</h2>
  <pre><code class="language-javascript">const greeting = (name) => {
  return \`Hello, \${name}!\`;
};

console.log(greeting("World"));</code></pre>
  
  <h2>Conclusion</h2>
  <p>This is the end of our <strong>example</strong>. Thanks for reading!</p>
  
  <blockquote>
    <p>"The best tools are the ones that respect your privacy."</p>
  </blockquote>
</article>`,
}

function loadExample(type) {
	html.value = examples[type]
	convert()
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
		min-height: 350px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.options-section {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	margin-bottom: 1.5rem;

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.options-grid {
	display: flex;
	flex-wrap: wrap;
	gap: 1.5rem;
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

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 1.5rem;
	flex-wrap: wrap;
}

.examples-section {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.examples-grid {
	display: flex;
	flex-wrap: wrap;
	gap: 0.75rem;
}

.example-btn {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	background: var(--bg-secondary);
	color: var(--text-primary);
	border: 1px solid var(--border);

	&:hover {
		border-color: var(--accent);
		transform: none;
		box-shadow: none;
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
