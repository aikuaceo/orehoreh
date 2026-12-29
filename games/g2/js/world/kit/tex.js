// 그림 불러오기: 여러 장을 한 묶음(배열 텍스처)으로 만들어 그리기 횟수와 텍스처 칸을 아낀다.
import { unz, grab } from '../../../shared/bin.js';
export const ENV_URL = new URL('../../../assets/env/', import.meta.url).href;
const jsonCache = new Map(), used = new Set();
// 창고의 상한: 장소를 짓기 시작할 때 opening(), 다 지으면 sweep(). 그 사이에 한 번도 찾지 않은 자료(지난 전투의 모형 묶음)는 버린다
export const drops = []; let bag = [];
export function opening() { used.clear(); return bag = [] }
export function sweep() { for (const u of [...jsonCache.keys()]) if (!used.has(u)) jsonCache.delete(u); for (const f of drops) f(used) }
export const touch = k => used.add(k);
export const loadJSON = p => { const u = ENV_URL + p; used.add(u); if (!jsonCache.has(u)) { const q = grab(u).then(r => r.json()).then(unz); jsonCache.set(u, q); q.catch(() => jsonCache.delete(u)) } return jsonCache.get(u) };   // 실패한 것은 남기지 않는다(다시 하기가 되도록)
export async function loadImage(p) { const b = await (await grab(ENV_URL + p)).blob(); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }) } catch { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b) }) } }
function pixels(img, w, h) { const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, w, h); return x.getImageData(0, 0, w, h).data }
// 같은 크기 그림 여러 장 → DataArrayTexture. 하나가 없으면 회색으로 채우고 계속한다.
export async function loadArray(THREE, paths, size, { srgb = false, aniso = 4, fill = [128, 128, 128] } = {}) {
  const n = paths.length, data = new Uint8Array(size * size * 4 * n), L = size * size * 4;
  await Promise.all(paths.map(async (p, i) => { try { const im = await loadImage(p); data.set(pixels(im, size, size), i * L); im.close?.() } catch (e) { console.warn(e.message); for (let k = i * L; k < (i + 1) * L; k += 4) { data[k] = fill[0]; data[k + 1] = fill[1]; data[k + 2] = fill[2]; data[k + 3] = 255 } } }));
  const t = new THREE.DataArrayTexture(data, size, size, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
export async function loadTex(THREE, p, { srgb = false, repeat = true, aniso = 4, flipY = false, mips = true } = {}) {
  let im; try { im = await loadImage(p) } catch (e) { console.warn(e.message); const t = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1); t.needsUpdate = true; return t }
  bag.push(im); const t = new THREE.Texture(im); t.flipY = flipY; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.needsUpdate = true; return t;
}
export function dataTex(THREE, data, w, h, { format = THREE.RGBAFormat, type = THREE.UnsignedByteType, mips = true, srgb = false, repeat = false } = {}) {
  const t = new THREE.DataTexture(data, w, h, format, type); t.magFilter = THREE.LinearFilter; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = mips; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
