// ── Paquete del idioma: Español (es) ───────────────────────────────────────
// Todo lo específico de este idioma vive en esta carpeta:
//   ui.json         → textos de interfaz
//   manifest.json   → metadatos de la PWA (nombre, descripción…)
//   soundtrack.json → pistas de la banda sonora
//   data/           → contenido narrado, jerárquico:
//                       campaigns/<id>.json  (campaña → escenarios → components → items)
//                       ambient.json         (config de audio ambiente)
//
// Para crear un idioma nuevo: copia esta carpeta a src/i18n/<código>/, traduce
// los .json (y, en su caso, apunta los audios a su versión localizada) y
// registra el idioma en src/i18n.js.
//
// Para añadir una campaña / escenario independiente: crea su .json en data/
// e impórtalo en el array correspondiente (campaigns / standalone).

import ui from "./ui.json";
import manifest from "./manifest.json";
import soundtrack from "./soundtrack.json";
import news from "./news.json";

import hermanosDeLasCenizas from "./data/campaigns/hermanos_de_las_cenizas.json";
import vastagosDeSangre from "./data/campaigns/vastagos_de_sangre.json";
import elLegadoDeDunwich from "./data/campaigns/el_legado_de_dunwich.json";
import elCaminoACarcosa from "./data/campaigns/el_camino_a_carcosa.json";
import laEraOlvidada from "./data/campaigns/la_era_olvidada.json";
import laNocheDeLaFanatica from "./data/campaigns/la_noche_de_la_fanatica.json";
import rastrosNingunaParte from "./data/standalone/rastros_ninguna_parte.json";
import sleepyHollow from "./data/standalone/sleepy_hollow.json";
import elDiaQueLaTierraAullo from "./data/standalone/el_dia_que_la_tierra_aullo.json";
import ambient from "./data/ambient.json";

import { composeContent } from "../../i18n/compose.js";

export default {
  code: "es",
  ui,
  manifest,
  soundtrack,
  news,
  appData: composeContent({
    chapter: "Capítulo 2",
    campaigns: [hermanosDeLasCenizas, vastagosDeSangre, laNocheDeLaFanatica, elLegadoDeDunwich, elCaminoACarcosa, laEraOlvidada ],
    standalone: [rastrosNingunaParte, elDiaQueLaTierraAullo, sleepyHollow ],
    ambientConfig: ambient.ambientConfig,
  }),
};
