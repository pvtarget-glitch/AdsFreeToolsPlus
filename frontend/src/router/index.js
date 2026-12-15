import { createRouter, createWebHashHistory } from 'vue-router'

// Views (основные страницы можно оставить как есть или тоже сделать lazy)
import About from '@/views/About.vue'
import Home from '@/views/Home.vue'
import PrivacyPolicy from '@/views/PrivacyPolicy.vue'
import Support from '@/views/Support.vue'

const routes = [
	{ path: '/media-downloader', name: 'MediaDownloader', component: () => import('@/tools/MediaDownloader.vue') },
	{ path: '/server-media-converter', name: 'ServerMediaConverter', component: () => import('@/tools/ServerMediaConverter.vue') },
	{ path: '/network-inspector', name: 'NetworkInspector', component: () => import('@/tools/NetworkInspector.vue') },
	{ path: '/web-reader', name: 'WebReader', component: () => import('@/tools/WebReader.vue') },

	// Main pages
	{
		path: '/',
		name: 'Home',
		component: Home,
		meta: { title: 'AdsFreeToolsPlus - Privacy-first toolkit' },
	},
	{
		path: '/about',
		name: 'About',
		component: About,
		meta: { title: 'About - AdsFreeToolsPlus' },
	},
	{
		path: '/support',
		name: 'Support',
		component: Support,
		meta: { title: 'Support Us - AdsFreeToolsPlus' },
	},
	{
		path: '/privacy',
		name: 'Privacy',
		component: PrivacyPolicy,
		meta: { title: 'Privacy Policy - AdsFreeToolsPlus' },
	},

	// Text & Data
	{
		path: '/tools/json-formatter',
		name: 'JsonFormatter',
		component: () => import('@/tools/JsonFormatter.vue'),
	},
	{
		path: '/tools/base64-encoder',
		name: 'Base64Encoder',
		component: () => import('@/tools/Base64Encoder.vue'),
	},
	{
		path: '/tools/url-encoder',
		name: 'UrlEncoder',
		component: () => import('@/tools/UrlEncoder.vue'),
	},
	{
		path: '/tools/markdown-to-html',
		name: 'MarkdownToHtml',
		component: () => import('@/tools/MarkdownToHtml.vue'),
	},
	{
		path: '/tools/html-to-markdown',
		name: 'HtmlToMarkdown',
		component: () => import('@/tools/HtmlToMarkdown.vue'),
	},
	{
		path: '/tools/lorem-generator',
		name: 'LoremGenerator',
		component: () => import('@/tools/LoremGenerator.vue'),
	},
	{
		path: '/tools/diff-checker',
		name: 'DiffChecker',
		component: () => import('@/tools/DiffChecker.vue'),
	},
	{
		path: '/tools/word-counter',
		name: 'WordCounter',
		component: () => import('@/tools/WordCounter.vue'),
	},
	{
		path: '/tools/text-cleaner',
		name: 'TextCleaner',
		component: () => import('@/tools/TextCleaner.vue'),
	},
	{
		path: '/tools/case-converter',
		name: 'CaseConverter',
		component: () => import('@/tools/CaseConverter.vue'),
	},
	{
		path: '/tools/char-frequency',
		name: 'CharFrequency',
		component: () => import('@/tools/CharFrequency.vue'),
	},
	{
		path: '/tools/text-to-speech',
		name: 'TextToSpeech',
		component: () => import('@/tools/TextToSpeech.vue'),
	},
	{
		path: '/tools/string-reverser',
		name: 'StringReverser',
		component: () => import('@/tools/StringReverser.vue'),
	},

	// Web & Social
	{
		path: '/tools/url-parser',
		name: 'UrlParser',
		component: () => import('@/tools/UrlParser.vue'),
	},
	{
		path: '/tools/slug-generator',
		name: 'SlugGenerator',
		component: () => import('@/tools/SlugGenerator.vue'),
	},
	{
		path: '/tools/meta-tags',
		name: 'MetaTags',
		component: () => import('@/tools/MetaTagsGenerator.vue'),
	},
	{
		path: '/tools/html-entities',
		name: 'HtmlEntities',
		component: () => import('@/tools/HtmlEntities.vue'),
	},
	{
		path: '/tools/instagram-bio',
		name: 'InstagramBio',
		component: () => import('@/tools/InstagramBio.vue'),
	},
	{
		path: '/tools/twitter-splitter',
		name: 'TwitterSplitter',
		component: () => import('@/tools/TwitterSplitter.vue'),
	},
	{
		path: '/tools/hashtag-generator',
		name: 'HashtagGenerator',
		component: () => import('@/tools/HashtagGenerator.vue'),
	},
	{
		path: '/tools/my-ip',
		name: 'MyIp',
		component: () => import('@/tools/MyIp.vue'),
	},
	{
		path: '/tools/subnet',
		name: 'SubnetCalculator',
		component: () => import('@/tools/SubnetCalculator.vue'),
	},
	{
		path: '/tools/http-status',
		name: 'HttpStatusCodes',
		component: () => import('@/tools/HttpStatusCodes.vue'),
	},

	// Security
	{
		path: '/tools/password-generator',
		name: 'PasswordGenerator',
		component: () => import('@/tools/PasswordGenerator.vue'),
	},
	{
		path: '/tools/hash-generator',
		name: 'HashGenerator',
		component: () => import('@/tools/HashGenerator.vue'),
	},
	{
		path: '/tools/uuid-generator',
		name: 'UuidGenerator',
		component: () => import('@/tools/UuidGenerator.vue'),
	},
	{
		path: '/tools/jwt-decoder',
		name: 'JwtDecoder',
		component: () => import('@/tools/JwtDecoder.vue'),
	},
	{
		path: '/tools/caesar-cipher',
		name: 'CaesarCipher',
		component: () => import('@/tools/CaesarCipher.vue'),
	},
	{
		path: '/tools/file-checksum',
		name: 'FileChecksum',
		component: () => import('@/tools/FileChecksum.vue'),
	},

	// Images
	{
		path: '/tools/image-compressor',
		name: 'ImageCompressor',
		component: () => import('@/tools/ImageCompressor.vue'),
	},
	{
		path: '/tools/image-resizer',
		name: 'ImageResizer',
		component: () => import('@/tools/ImageResizer.vue'),
	},
	{
		path: '/tools/image-to-base64',
		name: 'ImageToBase64',
		component: () => import('@/tools/ImageToBase64.vue'),
	},
	{
		path: '/tools/image-to-text',
		name: 'ImageToText',
		component: () => import('@/tools/ImageToText.vue'),
	},
	{
		path: '/tools/qr-code-generator',
		name: 'QrCodeGenerator',
		component: () => import('@/tools/QrCodeGenerator.vue'),
	},
	{
		path: '/tools/favicon',
		name: 'FaviconGenerator',
		component: () => import('@/tools/FaviconGenerator.vue'),
	},
	{
		path: '/tools/lorem-picsum',
		name: 'LoremPicsum',
		component: () => import('@/tools/LoremPicsum.vue'),
	},
	{
		path: '/tools/video-to-gif',
		name: 'VideoToGif',
		component: () => import('@/tools/VideoToGif.vue'),
	},
	{
		path: '/tools/heic-converter',
		name: 'HeicConverter',
		component: () => import('@/tools/HeicConverter.vue'),
	},
	{
		path: '/tools/screen-recorder',
		name: 'ScreenRecorder',
		component: () => import('@/tools/ScreenRecorder.vue'),
	},
	{
		path: '/tools/audio-recorder',
		name: 'AudioRecorder',
		component: () => import('@/tools/AudioRecorder.vue'),
	},
	{
		path: '/tools/photo-filters',
		name: 'PhotoFilters',
		component: () => import('@/tools/PhotoFilters.vue'),
	},

	// PDF
	{
		path: '/tools/markdown-to-pdf',
		name: 'MarkdownToPdf',
		component: () => import('@/tools/MarkdownToPdf.vue'),
	},
	{
		path: '/tools/text-to-pdf',
		name: 'TextToPdf',
		component: () => import('@/tools/TextToPdf.vue'),
	},
	{
		path: '/tools/images-to-pdf',
		name: 'ImagesToPdf',
		component: () => import('@/tools/ImagesToPdf.vue'),
	},
	{
		path: '/tools/pdf-to-text',
		name: 'PdfToText',
		component: () => import('@/tools/PdfToText.vue'),
	},
	{
		path: '/tools/pdf-to-images',
		name: 'PdfToImages',
		component: () => import('@/tools/PdfToImages.vue'),
	},
	{
		path: '/tools/pdf-merger',
		name: 'PdfMerger',
		component: () => import('@/tools/PdfMerger.vue'),
	},

	// CSS
	{
		path: '/tools/color-converter',
		name: 'ColorConverter',
		component: () => import('@/tools/ColorConverter.vue'),
	},
	{
		path: '/tools/gradient-generator',
		name: 'GradientGenerator',
		component: () => import('@/tools/GradientGenerator.vue'),
	},
	{
		path: '/tools/box-shadow-generator',
		name: 'BoxShadowGenerator',
		component: () => import('@/tools/BoxShadowGenerator.vue'),
	},
	{
		path: '/tools/flexbox',
		name: 'Flexbox',
		component: () => import('@/tools/FlexboxPlayground.vue'),
	},
	{
		path: '/tools/grid',
		name: 'GridPlayground',
		component: () => import('@/tools/GridPlayground.vue'),
	},
	{
		path: '/tools/border-radius',
		name: 'BorderRadius',
		component: () => import('@/tools/BorderRadiusGenerator.vue'),
	},
	{
		path: '/tools/css-triangle',
		name: 'CssTriangle',
		component: () => import('@/tools/CssTriangleGenerator.vue'),
	},
	{
		path: '/tools/font-pairing',
		name: 'FontPairing',
		component: () => import('@/tools/FontPairing.vue'),
	},
	{
		path: '/tools/aspect-ratio',
		name: 'AspectRatio',
		component: () => import('@/tools/AspectRatio.vue'),
	},
	{
		path: '/tools/svg-optimizer',
		name: 'SvgOptimizer',
		component: () => import('@/tools/SvgOptimizer.vue'),
	},

	// Math
	{
		path: '/tools/percentage',
		name: 'PercentageCalculator',
		component: () => import('@/tools/PercentageCalculator.vue'),
	},
	{
		path: '/tools/unit-converter',
		name: 'UnitConverter',
		component: () => import('@/tools/UnitConverter.vue'),
	},
	{
		path: '/tools/currency-converter',
		name: 'CurrencyConverter',
		component: () => import('@/tools/CurrencyConverter.vue'),
	},
	{
		path: '/tools/loan-calculator',
		name: 'LoanCalculator',
		component: () => import('@/tools/LoanCalculator.vue'),
	},
	{
		path: '/tools/tip-calculator',
		name: 'TipCalculator',
		component: () => import('@/tools/TipCalculator.vue'),
	},
	{
		path: '/tools/number-base',
		name: 'NumberBaseConverter',
		component: () => import('@/tools/NumberBaseConverter.vue'),
	},
	{
		path: '/tools/binary-converter',
		name: 'BinaryConverter',
		component: () => import('@/tools/BinaryConverter.vue'),
	},

	// Time
	{
		path: '/tools/timestamp-converter',
		name: 'TimestampConverter',
		component: () => import('@/tools/TimestampConverter.vue'),
	},
	{
		path: '/tools/discord-timestamp',
		name: 'DiscordTimestamp',
		component: () => import('@/tools/DiscordTimestamp.vue'),
	},
	{
		path: '/tools/date-difference',
		name: 'DateDifference',
		component: () => import('@/tools/DateDifference.vue'),
	},
	{
		path: '/tools/days-counter',
		name: 'DaysCounter',
		component: () => import('@/tools/DaysCounter.vue'),
	},
	{
		path: '/tools/cron-generator',
		name: 'CronGenerator',
		component: () => import('@/tools/CronGenerator.vue'),
	},
	{
		path: '/tools/stopwatch',
		name: 'Stopwatch',
		component: () => import('@/tools/Stopwatch.vue'),
	},

	// Dev
	{
		path: '/tools/api-formatter',
		name: 'ApiFormatter',
		component: () => import('@/tools/ApiFormatter.vue'),
	},
	{
		path: '/tools/regex-tester',
		name: 'RegexTester',
		component: () => import('@/tools/RegexTester.vue'),
	},
	{
		path: '/tools/csv-to-json',
		name: 'CsvToJson',
		component: () => import('@/tools/CsvToJson.vue'),
	},
	{
		path: '/tools/json-to-csv',
		name: 'JsonToCsv',
		component: () => import('@/tools/JsonToCsv.vue'),
	},
	{
		path: '/tools/xml-to-json',
		name: 'XmlToJson',
		component: () => import('@/tools/XmlToJson.vue'),
	},
	{
		path: '/tools/yaml-to-json',
		name: 'YamlToJson',
		component: () => import('@/tools/YamlToJson.vue'),
	},
	{
		path: '/tools/json-to-yaml',
		name: 'JsonToYaml',
		component: () => import('@/tools/JsonToYaml.vue'),
	},
	{
		path: '/tools/file-format-info',
		name: 'FileFormatInfo',
		component: () => import('@/tools/FileFormatInfo.vue'),
	},
	{
		path: '/tools/key-code',
		name: 'KeyCodeTester',
		component: () => import('@/tools/KeyCodeTester.vue'),
	},
	{
		path: '/tools/chmod-calculator',
		name: 'ChmodCalculator',
		component: () => import('@/tools/ChmodCalculator.vue'),
	},

	// Misc
	{
		path: '/tools/random-number',
		name: 'RandomNumber',
		component: () => import('@/tools/RandomNumberGenerator.vue'),
	},
	{
		path: '/tools/dice-roller',
		name: 'DiceRoller',
		component: () => import('@/tools/DiceRoller.vue'),
	},
	{
		path: '/tools/decision-maker',
		name: 'DecisionMaker',
		component: () => import('@/tools/DecisionMaker.vue'),
	},
	{
		path: '/tools/name-generator',
		name: 'NameGenerator',
		component: () => import('@/tools/NameGenerator.vue'),
	},
	{
		path: '/tools/morse-code',
		name: 'MorseCode',
		component: () => import('@/tools/MorseCode.vue'),
	},
	{
		path: '/tools/device-info',
		name: 'DeviceInfo',
		component: () => import('@/tools/DeviceInfo.vue'),
	},
	{
		path: '/tools/piano',
		name: 'VirtualPiano',
		component: () => import('@/tools/VirtualPiano.vue'),
	},
]

const router = createRouter({
	history: createWebHashHistory(import.meta.env.BASE_URL),
	routes,
	scrollBehavior(to, from, savedPosition) {
		if (savedPosition) return savedPosition
		return { top: 0 }
	},
})

router.beforeEach((to, from, next) => {
	document.title = to.meta.title || 'AdsFreeToolsPlus'
	next()
})

export default router
