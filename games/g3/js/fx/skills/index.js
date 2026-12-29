import * as fire from './fire.js'; import * as ice from './ice.js'; import * as thunder from './thunder.js'; import * as wind from './wind.js'; import * as blade from './blade.js'; import { mumyeonggeom } from './ultimate.js';
// 기술 id → {meta, run(k, cast, opts)}
export const SKILLS = { ...fire, ...ice, ...thunder, ...wind, ...blade, mumyeonggeom };
