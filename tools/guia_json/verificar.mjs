// Ejecutar con node verificar.mjs <directorio de resultados> [raíz del proyecto]
import { readFileSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import assert from 'node:assert/strict';
import { runInNewContext } from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = resolve(process.argv[3] || '.');
const output = resolve(process.argv[2]);
const read = p => readFileSync(p, 'utf8');
const profiles = JSON.parse(read(fileURLToPath(new URL('./perfiles.json', import.meta.url))));
const js = read(join(root, 'src/main.js'));
const start = js.indexOf('const NAV_SEP');
const end = js.indexOf('function trackAudioPlay', start);
assert.ok(start >= 0 && end > start, 'Revisar el inicio y fin del bloque de navegación de main.js');

for (const folder of ['solo_pdf', 'combinados']) {
  const campaigns = profiles.map(p => JSON.parse(read(join(output, folder, p.id + '.json'))));
  const select = runInNewContext(js.slice(start,end) + '\nresolveNavItems', {appData: { campaigns }});
  let routes = 0, voices = 0, pending = 0;
  const ids = new Set();
  for (const c of campaigns) {
    const nav = {sectionId: c.id, sectionType: c.type};
    const verify = (scenarioId, componentType, component) => {
      const result = select({...nav, scenarioId, componentType});
      assert.equal(result.groups[0].items, component.items, c.id + '/' + scenarioId + '/' + componentType);
      routes++;
      for (const it of component.items) {
        assert.ok(!ids.has(it.id), it.id);
        ids.add(it.id);
        for (const seg of it.segments || [it]) {
          const src = seg.src ?? seg.audio;
          assert.equal(typeof src, 'string', it.id);
          if (src) {
            assert.ok(existsSync(join(root, 'public', src)), src);
            voices++;
          } else pending++;
        }
      }
    };
    verify(null, '__intro__', c.intro);
    for (const s of c.scenarios) {
      for (const comp of s.components) verify(s.id, comp.type, comp);
    }
  }
  console.log(folder, {rutas: routes, entradas: ids.size, audiosLocales: voices, sinAudio: pending});
}
