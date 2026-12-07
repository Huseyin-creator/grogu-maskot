import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { compileAnimation, svgDocument } from './mascot-pixel-art.mjs';
import { buildGroguStates } from './grogu-pixel-art.mjs';

// Grogu is a separate collection: its own folder, manifest, artwork and preview.
const root = fileURLToPath(new URL('../', import.meta.url));
const reference = JSON.parse(await readFile(path.join(root, 'src/components/claude-mascot/reference-artwork.json'), 'utf8'));
const animations = buildGroguStates(reference).map(compileAnimation);
const destination = path.join(root, 'public/mascot/grogu');
await mkdir(destination, { recursive: true });
for (const animation of animations) await writeFile(path.join(destination, `${animation.id}.svg`), svgDocument(animation));
const groupOf = s => s.collection === 'fluid' ? 'fluid' : s.id.startsWith('gag-') ? 'gag' : s.accessory ? 'accessory' : 'activity';
const metadata = animations.map(({ css, markup, ...item }) => ({ ...item, group: groupOf(item), file: `grogu/${item.id}.svg` }));
await writeFile(path.join(destination, 'manifest.json'), JSON.stringify({
  version: 1, character: 'grogu', background: 'transparent', viewBox: '-20 -40 240 220', doneDisplayMs: 5000, states: metadata,
}, null, 2) + '\n');
await writeFile(path.join(root, 'src/components/claude-mascot/grogu-artwork.json'), JSON.stringify({ states: animations }) + '\n');

const groups = [['activity', 'Activities'], ['fluid', 'Extended activities'], ['gag', 'Gags'], ['accessory', 'Accessories']];
const sprite = s => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${s.viewBox.join(' ')}" class="cm-root" data-state="${s.name}" role="img" aria-label="${s.label}" shape-rendering="crispEdges"><title>${s.label}</title>${s.markup}</svg>`;
const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Grogu pixel mascot / ${animations.length} states</title><style>
${animations.map(s => s.css).join('\n')}
:root{--ink:#1f261b;--muted:#5d6656;--line:#c9cfbf;--paper:#eef1e8;--tile:#e3e8da;--accent:#5f8a45}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 "Avenir Next","Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}main{max-width:1250px;margin:auto;padding:36px 28px 64px}
a{color:inherit}header{display:flex;align-items:end;justify-content:space-between;gap:24px;padding-bottom:24px;border-bottom:1px solid var(--line)}h1{font-size:clamp(32px,4.6vw,56px);line-height:1.05;font-weight:600;letter-spacing:-.03em;margin:8px 0 0;text-wrap:balance}header p{font-size:14px;margin:0;max-width:340px;color:var(--muted);text-wrap:pretty}
.studio{display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,1fr);gap:32px;margin:28px 0 36px}.surface{--a:#e3e8da;--b:#f4f6ef;background-color:var(--b);background-image:conic-gradient(var(--a) 25%,transparent 0 50%,var(--a) 0 75%,transparent 0);background-size:20px 20px}body[data-backdrop=dark] .surface{--a:#262b22;--b:#30362b}body[data-backdrop=light] .surface{background:#fbfcf8}
.hero{min-height:420px;display:grid;place-items:center;border:1px solid var(--line)}.hero .cm-root{width:min(440px,100%);height:auto;display:block}h2{font-size:28px;font-weight:600;margin:4px 0 8px}.description{font-size:14px;color:var(--muted);min-height:44px;margin:0 0 14px}
.options{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 18px;max-height:260px;overflow:auto}button,select,.download{font:13px/1.3 inherit;font-family:inherit;color:inherit;border:1px solid #b5bda9;background:transparent;padding:9px 12px;min-height:44px;cursor:pointer;transition:background-color .15s ease,transform .12s ease}button:active,.download:active{transform:scale(.96)}button[aria-pressed=true]{background:var(--ink);color:#fbfcf8;border-color:var(--ink)}button:focus-visible,select:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.settings{display:flex;gap:14px;flex-wrap:wrap;align-items:center;font-size:13px;margin-bottom:18px}label{display:flex;gap:7px;align-items:center}input[type=checkbox]{width:18px;height:18px;accent-color:var(--ink)}.download{display:inline-flex;align-items:center;text-decoration:none;background:var(--accent);border-color:var(--accent);color:#fbfcf8;font-weight:600}
.section-heading{display:flex;align-items:baseline;justify-content:space-between;gap:20px;border-bottom:1px solid var(--line);padding-bottom:10px;margin-top:36px}.section-heading h2{font-size:24px}.section-heading span{font-size:13px;color:var(--muted)}
.gallery{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:16px;margin-top:18px}.sample{width:100%;padding:0;text-align:left;border:0;background:none;min-height:0}.sample .surface{display:grid;place-items:center;aspect-ratio:1;border:1px solid var(--line)}.sample .cm-root{width:100%;height:auto;display:block}.sample footer{padding:8px 0;font-size:12px}.sample[aria-pressed=true]{background:none;color:inherit}.sample[aria-pressed=true] .surface{outline:2px solid var(--accent);outline-offset:-2px}
.walk-lane{height:180px;position:relative;overflow:hidden;border:1px solid var(--line);margin:18px 0}.walk-traveler{width:100%;position:absolute;top:0;left:0;animation:cm-travel-right 8s linear infinite}.walk-traveler .cm-root{display:block;width:180px;height:180px}.walk-lane[data-paused=true] .walk-traveler{animation-play-state:paused}@keyframes cm-travel-right{from{transform:translateX(-180px)}to{transform:translateX(100%)}}@media(prefers-reduced-motion:reduce){.walk-traveler{animation:none;transform:none}button,.download{transition:none}}
.notes{font-size:13px;color:var(--muted);margin-top:24px}
@media(max-width:760px){main{padding:24px 16px}header{display:block}header p{margin-top:14px;max-width:none}.studio{grid-template-columns:1fr;gap:20px}.hero{min-height:300px}.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}.section-heading{display:block}}
</style></head><body data-backdrop="checker"><main>
<p class="notes" style="margin-top:0"><a href="index.html">Back to the Clawd collection</a></p>
<header><div><h1>Grogu, in ${animations.length} pixel states</h1></div><p>A separate character drawn on the same block grid. Every activity, extended story, gag and accessory keeps the original timing. Private use only.</p></header>
<section class="studio" aria-label="Animation preview"><div class="hero surface" id="hero">${sprite(animations[0])}</div><div class="controls"><h2 id="state-title">${animations[0].title}</h2><p class="description" id="state-description">${animations[0].description}</p><div class="options" aria-label="Choose a state">${animations.map(s => `<button type="button" data-select="${s.name}" aria-pressed="${s.id === 'idle'}">${s.id}</button>`).join('')}</div><div class="settings"><label><input id="paused" type="checkbox">Pause</label><label>Speed<select id="speed"><option value="2">0.5x</option><option value="1" selected>1x</option><option value="0.5">2x</option></select></label><label>Canvas<select id="backdrop"><option value="checker">Checker</option><option value="light">Light</option><option value="dark">Dark</option></select></label><button type="button" id="replay">Replay</button></div><a id="download" class="download" href="grogu/idle.svg" download>Download idle.svg</a> <a id="download-gif" class="download" href="grogu/gifs/idle.gif" download>Download idle.gif</a></div></section>
${groups.map(([key, title]) => { const list = metadata.filter(s => s.group === key); return `<div class="section-heading"><h2>${title}</h2><span>${list.length} states</span></div><section class="gallery" aria-label="${title}">${animations.filter(s => groupOf(s) === key).map(s => `<button class="sample" type="button" data-select="${s.name}" aria-pressed="${s.id === 'idle'}" aria-label="Preview ${s.title}"><div class="surface">${sprite(s)}</div><footer>${s.id}</footer></button>`).join('')}</section>`; }).join('\n')}
<div class="section-heading"><h2>Walking across a screen</h2><span>Gait loops in place; the wrapper moves.</span></div><div class="walk-lane surface" id="walk-lane"><div class="walk-traveler">${sprite(animations.find(s => s.id === 'walking'))}</div></div>
<p class="notes">Done plays once and settles into its resting pose. Downloaded SVGs and GIFs have no background.</p>
</main><script>
const states=${JSON.stringify(metadata.map(({ name, id, title, description, viewBox, label }) => ({ name, id, title, description, viewBox, label })))};
const markup=${JSON.stringify(Object.fromEntries(animations.map(s => [s.name, s.markup])))};
const hero=document.getElementById('hero');let selected='grogu-idle';
function settings(){document.querySelectorAll('.cm-root').forEach(svg=>{svg.dataset.paused=document.getElementById('paused').checked?'true':'false';svg.style.setProperty('--cm-tempo',document.getElementById('speed').value);});document.body.dataset.backdrop=document.getElementById('backdrop').value;document.getElementById('walk-lane').dataset.paused=String(document.getElementById('paused').checked);}
function show(name){const s=states.find(x=>x.name===name);selected=name;const svg=hero.querySelector('svg').cloneNode(false);svg.setAttribute('viewBox',s.viewBox.join(' '));svg.dataset.state=name;svg.setAttribute('aria-label',s.label);svg.innerHTML='<title>'+s.label+'</title>'+markup[name];hero.replaceChildren(svg);document.getElementById('state-title').textContent=s.title;document.getElementById('state-description').textContent=s.description;document.querySelectorAll('[data-select]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.select===name)));const d=document.getElementById('download');d.href='grogu/'+s.id+'.svg';d.textContent='Download '+s.id+'.svg';const g=document.getElementById('download-gif');g.href='grogu/gifs/'+s.id+'.gif';g.textContent='Download '+s.id+'.gif';settings();}
document.querySelectorAll('[data-select]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.select)));document.getElementById('replay').addEventListener('click',()=>show(selected));['paused','speed','backdrop'].forEach(id=>document.getElementById(id).addEventListener('change',settings));
const initial=location.hash.slice(1);if(states.some(s=>s.id===initial))show('grogu-'+initial);else settings();
</script></body></html>`;
await writeFile(path.join(root, 'public/mascot/grogu.html'), html);
console.log(`Built ${animations.length} Grogu states and preview at /mascot/grogu.html`);
