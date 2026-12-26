// The time in three cities on the Pocket Time Buddy card, coloured as the app does: work, early or late, night.
function draw() {
  for (const clock of document.querySelectorAll('[data-zone]')) {
    const time = new Date().toLocaleTimeString('en-GB', {timeZone: clock.dataset.zone, hour: '2-digit', minute: '2-digit'})
    const hour = parseInt(time)
    clock.className = hour >= 8 && hour < 18 ? 'w' : hour >= 6 && hour < 22 ? 'e' : 'n'
    clock.querySelector('b').textContent = time
  }
}
draw()
setInterval(draw, 5000)
