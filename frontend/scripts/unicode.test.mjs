import { test } from 'node:test'
import assert from 'node:assert/strict'
import { fonts, graphemes } from '../src/utils/unicode.js'

const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
const digits = '0123456789'
for (const [name, transform] of Object.entries(fonts)) {
  test(name + ': complete alphabet, digits and intact non-Latin text', () => {
    const result = transform(letters + digits)
    assert.equal(Array.from(result).length, 62)
    assert.doesNotMatch(result, /[\p{Cs}\p{Cn}\uFFFD]/u)
    assert.equal(transform('Я ✨ 👩🏽‍💻 𝐀'), 'Я ✨ 👩🏽‍💻 𝐀')
    if (name === 'Square') {
      assert.deepEqual(Array.from(transform(letters), c => c.codePointAt(0)),
        Array.from(letters, (_, i) => 0x1f170 + i % 26))
    } else if (name === 'Flip') {
      assert.equal(transform(letters), '∀𐐒ƆDƎℲפHIſʞ˥WNOԀÒᴚS⊥∩ΛMX⅄Zɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz')
    } else {
      assert.equal(result.normalize('NFKC'), letters + digits)
      assert.doesNotMatch(transform(letters), /[A-Za-z]/)
    }
    const numbers = { Bold: '𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗', Monospace: '𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿',
      'Double Struck': '𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡', Bubbles: '⓪①②③④⑤⑥⑦⑧⑨' }
    assert.equal(transform(digits), numbers[name] ?? digits)
  })
}

test('historical letters, mixed styles and grapheme boundaries', () => {
  assert.equal(fonts.Italic('Bh'), '𝐵ℎ')
  assert.equal(fonts.Script('BDe'), 'ℬ𝒟ℯ')
  assert.equal(fonts.Gothic('CHIRZ'), 'ℭℌℑℜℨ')
  assert.equal(fonts['Double Struck']('CHNPQRZ'), 'ℂℍℕℙℚℝℤ')
  assert.deepEqual(graphemes('𝐀👩🏽‍💻е́').reverse(), ['е́', '👩🏽‍💻', '𝐀'])
})
