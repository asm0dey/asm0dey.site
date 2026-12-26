// Kurt from Ankim's KurtDrawing.kt: a box 170 high with his neck near the right edge.
// His body grows quickly at first, then slower. Each week adds a stripe to his sweater, knitted upwards
// a seventh a day; darker wool shows what is still missing.
const box = document.querySelector('[data-kurt]'), slider = document.getElementById('days'), label = document.getElementById('n')
const rect = (x, y, w, h, fill, rx = 0) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}"/>`

function draw() {
  const days = +slider.value, width = 170 * box.clientWidth / box.clientHeight
  const neck = width - Math.max(8, width * .05) - 73
  const longest = neck - Math.max(8, width * .05) - 30
  const body = 34 + (longest - 34) * Math.sqrt((days - 1) / 59), back = neck - body
  const stripes = Math.ceil(days / 7), knitted = 46 * (days % 7 || 7) / 7
  const roomy = (body - 18) / stripes, step = roomy >= 11.9 ? roomy : (body - 30) / Math.max(1, stripes - 1)
  const leg = x => rect(x, 114, 15, 38, '#6B3517', 7)
  const stripe = (_, i) => {
    const x = back + 12 + i * step
    return i < stripes - 1 ? rect(x, 88, Math.min(7, step * .45), 46, '#FFD23F')
      : rect(x, 88, 7, 46, '#0000002E') + rect(x, 134 - knitted, 7, knitted, '#FFD23F')
  }
  label.textContent = days === 1 ? '1 day' : `${days} days`
  box.innerHTML = `<svg viewBox="0 0 ${width} 170" role="img" aria-label="Kurt, a dachshund in a striped red sweater">
    ${rect(0, 146, width, 24, '#7FBDEB')}
    <path transform="translate(${back})" d="M-8 104q-24-8-22-34" fill="none" stroke="#8A4B26" stroke-width="9" stroke-linecap="round"/>
    ${[back - 10, back + 8, neck - 10, neck + 8].map(leg).join('')}
    ${rect(back - 18, 88, body + 44, 46, '#8A4B26', 23)}${rect(back + 4, 88, body - 6, 46, '#E5383B')}
    ${Array.from({length: stripes}, stripe).join('')}
    <g transform="translate(${neck - 200})"><path d="M202 111L206 66L236 66L226 111Z" fill="#8A4B26"/><circle cx="220" cy="60" r="23" fill="#8A4B26"/><rect x="218" y="54" width="50" height="22" rx="11" fill="#A8622F"/><circle cx="266" cy="58" r="6.5" fill="#1B1020"/><path d="M240 71q10 6 20-1" fill="none" stroke="#1B1020" stroke-width="2.5" stroke-linecap="round"/><path d="M208 42q-26 8-18 46q16 8 24-10z" fill="#5A2A10"/><circle cx="230" cy="52" r="4" fill="#1B1020"/><circle cx="231.4" cy="50.6" r="1.33" fill="#fff"/></g></svg>`
}

slider.closest('.grow').hidden = false
slider.addEventListener('input', draw)
new ResizeObserver(draw).observe(box)
draw()
