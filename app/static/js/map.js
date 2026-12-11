// FIPS numeric ID (us-atlas) -> state code. Names come from STATE_NAMES (set in index.html).
const fipsToCode = {
  1:'AL', 2:'AK', 4:'AZ', 5:'AR', 6:'CA', 8:'CO', 9:'CT', 10:'DE', 12:'FL',
  13:'GA', 15:'HI', 16:'ID', 17:'IL', 18:'IN', 19:'IA', 20:'KS', 21:'KY',
  22:'LA', 23:'ME', 24:'MD', 25:'MA', 26:'MI', 27:'MN', 28:'MS', 29:'MO',
  30:'MT', 31:'NE', 32:'NV', 33:'NH', 34:'NJ', 35:'NM', 36:'NY', 37:'NC',
  38:'ND', 39:'OH', 40:'OK', 41:'OR', 42:'PA', 44:'RI', 45:'SC', 46:'SD',
  47:'TN', 48:'TX', 49:'UT', 50:'VT', 51:'VA', 53:'WA', 54:'WV', 55:'WI', 56:'WY'
};

const W = 960, H = 600;
const tooltip      = document.getElementById('tooltip');
const mapContainer = document.getElementById('map-container');
const mapEl        = document.getElementById('map');

const svg = d3.select('#map').append('svg')
  .attr('viewBox', `0 0 ${W} ${H}`)
  .attr('preserveAspectRatio', 'xMidYMid meet');

const projection = d3.geoAlbersUsa().scale(1300).translate([W / 2, H / 2]);
const pathGen    = d3.geoPath().projection(projection);

d3.json('https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json').then(us => {
  mapEl.querySelector('.map-loading')?.remove();
  const states = topojson.feature(us, us.objects.states);

  svg.selectAll('.state')
    .data(states.features.filter(d => fipsToCode[+d.id]))
    .join('path')
    .attr('class', 'state')
    .attr('d', pathGen)
    .attr('tabindex', 0)
    .attr('role', 'link')
    .attr('aria-label', d => STATE_NAMES[fipsToCode[+d.id]])
    .on('mousemove', function (event, d) {
      const rect = mapContainer.getBoundingClientRect();
      tooltip.textContent   = STATE_NAMES[fipsToCode[+d.id]];
      tooltip.style.opacity = '1';
      tooltip.style.left    = (event.clientX - rect.left + 14) + 'px';
      tooltip.style.top     = (event.clientY - rect.top  - 40) + 'px';
    })
    .on('mouseleave', () => { tooltip.style.opacity = '0'; })
    .on('click', (event, d) => go(fipsToCode[+d.id]))
    .on('keydown', (event, d) => { if (event.key === 'Enter') go(fipsToCode[+d.id]); });

  svg.append('path')
    .datum(topojson.mesh(us, us.objects.states, (a, b) => a !== b))
    .attr('class', 'state-borders')
    .attr('d', pathGen);
}).catch(() => {
  mapEl.innerHTML = '<p class="map-loading">Couldn\'t load the map. Check your internet connection and refresh.</p>';
});

function go(code) {
  if (code) window.location.href = STATE_URL.replace('XX', code);
}
