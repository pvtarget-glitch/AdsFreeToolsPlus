const segmenter = typeof Intl.Segmenter === 'function'
  ? new Intl.Segmenter(undefined, { granularity: 'grapheme' }) : null

export function graphemes(text) {
  return segmenter ? Array.from(segmenter.segment(text), part => part.segment) : Array.from(text)
}

const latin = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
const run = (start, length) => Array.from({ length }, (_, i) => String.fromCodePoint(start + i))

// Unicode places several historic letters in Letterlike Symbols, outside the mathematical block.
function style(letters, digits = '0123456789', exceptions = {}) {
  const table = new Map(Array.from(latin, (char, i) => [char, exceptions[char] ?? (i < 52 ? letters[i] : digits[i - 52])]))
  return text => Array.from(text, char => table.get(char) ?? char).join('')
}

const squares = run(0x1f170, 26)
export const fonts = {
  Bold: style(run(0x1d400, 52), run(0x1d7ce, 10)),
  Italic: style(run(0x1d434, 52), undefined, { h: 'ℎ' }),
  Script: style(run(0x1d49c, 52), undefined, {
    B: 'ℬ', E: 'ℰ', F: 'ℱ', H: 'ℋ', I: 'ℐ', L: 'ℒ', M: 'ℳ', R: 'ℛ', e: 'ℯ', g: 'ℊ', o: 'ℴ',
  }),
  'Double Struck': style(run(0x1d538, 52), run(0x1d7d8, 10), {
    C: 'ℂ', H: 'ℍ', N: 'ℕ', P: 'ℙ', Q: 'ℚ', R: 'ℝ', Z: 'ℤ',
  }),
  Monospace: style(run(0x1d670, 52), run(0x1d7f6, 10)),
  Bubbles: style(run(0x24b6, 52), ['⓪', ...run(0x2460, 9)]),
  Square: style([...squares, ...squares]),
  Gothic: style(run(0x1d504, 52), undefined, { C: 'ℭ', H: 'ℌ', I: 'ℑ', R: 'ℜ', Z: 'ℨ' }),
  Flip: style(Array.from('∀𐐒ƆDƎℲפHIſʞ˥WNOԀÒᴚS⊥∩ΛMX⅄Zɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz')),
}
