// What can be adjusted, how it is labelled, and the starting values.

export const LIP_COLORS = [
  { name: '로즈', c: '#c9506a' }, { name: '코랄', c: '#e56b55' }, { name: '레드', c: '#c62837' },
  { name: '핑크', c: '#e2709a' }, { name: '누드', c: '#b9766a' }, { name: '플럼', c: '#8e3554' },
];
export const BLUSH_COLORS = [
  { name: '피치', c: '#f09a7e' }, { name: '핑크', c: '#ee8fa4' }, { name: '코랄', c: '#ef7d6b' }, { name: '로즈', c: '#d9778c' },
];

const bi = (key, label, hint) => ({ key, label, min: -100, max: 100, hint });
const uni = (key, label, hint) => ({ key, label, min: 0, max: 100, hint });
const g = o => ({ ...o, scope: 'global' });

// Per-face controls (the 인물 tool).
export const PORTRAIT = [
  { id: 'skin', title: '피부', items: [
    uni('smooth', '매끄럽게'), uni('blemish', '잡티·잔주름'), uni('even', '톤 고르게'), uni('bright', '화사하게'),
    uni('darkCircle', '다크서클'), g(uni('texKeep', '피부결 살리기')),
  ] },
  { id: 'shape', title: '얼굴형', items: [
    bi('faceSize', '얼굴 크기'), bi('faceWidth', '얼굴 폭'), bi('cheekbone', '광대'), bi('jaw', '턱선'),
    uni('vline', '브이라인'), bi('chinLen', '턱 길이'), bi('forehead', '이마 높이'),
  ] },
  { id: 'eyes', title: '눈·눈썹', items: [
    bi('eyeSize', '눈 크기'), bi('eyeHeight', '눈 세로'), bi('eyeDist', '눈 사이'), bi('eyeTilt', '눈꼬리'),
    uni('eyeBright', '눈 밝게'), uni('eyeSharp', '또렷하게'), bi('browHeight', '눈썹 높이'), uni('browDark', '눈썹 진하게'),
  ] },
  { id: 'nose', title: '코·입·치아', items: [
    bi('noseSize', '코 크기'), bi('noseWidth', '콧볼'), bi('noseLen', '코 길이'), bi('mouthSize', '입 크기'),
    uni('smile', '입꼬리 올리기'), bi('philtrum', '인중 길이'), uni('teeth', '치아 미백'),
  ] },
  { id: 'makeup', title: '메이크업', items: [
    uni('lip', '입술'), { type: 'swatch', key: 'lipColor', label: '입술 색', colors: LIP_COLORS },
    uni('blush', '블러셔'), { type: 'swatch', key: 'blushColor', label: '블러셔 색', colors: BLUSH_COLORS },
    uni('contour', '입체감'),
  ] },
  { id: 'body', title: '체형', note: '얼굴 위치를 기준으로 주변을 늘리거나 줄입니다. 옆 사람과 가까우면 함께 움직일 수 있어요.', items: [
    bi('headSize', '머리 크기'), bi('neckLen', '목 길이'), bi('shoulder', '어깨 너비'), bi('bodyWidth', '몸 폭'),
  ] },
];

export const ADJUST = [
  { id: 'light', title: '빛', items: [bi('exposure', '노출'), bi('contrast', '대비'), bi('highlights', '밝은 영역'), bi('shadows', '어두운 영역')] },
  { id: 'color', title: '색', items: [bi('sat', '채도'), bi('vib', '생동감'), bi('temp', '색온도'), bi('tint', '색조')] },
  { id: 'mood', title: '분위기', items: [uni('fade', '페이드'), bi('vignette', '비네트'), uni('grain', '그레인')] },
];

export const DETAIL = [
  { id: 'detail', title: '선명도', items: [uni('sharp', '선명하게'), bi('clarity', '디테일'), uni('denoise', '노이즈 줄이기')] },
];

export const BACKGROUND = [
  { id: 'bg', title: '배경', items: [uni('bgBlur', '배경 흐림'), bi('bgDim', '배경 어둡게'), bi('bgSat', '배경 채도')] },
];

export const FACE_DEFAULTS = Object.freeze(Object.fromEntries(
  PORTRAIT.flatMap(s => s.items).filter(i => i.scope !== 'global').map(i => [i.key, 0]),
));

export const GLOBAL_DEFAULTS = Object.freeze({
  texKeep: 70,
  exposure: 0, contrast: 0, highlights: 0, shadows: 0, sat: 0, vib: 0, temp: 0, tint: 0, fade: 0, vignette: 0, grain: 0,
  sharp: 0, clarity: 0, denoise: 0,
  bgBlur: 0, bgDim: 0, bgSat: 0,
  look: 'none', lookAmt: 100,
});

export const PRESETS = [
  { id: 'natural', name: '자연스럽게', p: { smooth: 35, blemish: 45, even: 25, bright: 10, darkCircle: 30, teeth: 25, eyeBright: 20 } },
  { id: 'bright', name: '화사하게', p: { smooth: 55, blemish: 60, even: 40, bright: 35, darkCircle: 50, teeth: 45, eyeBright: 35, lip: 25, blush: 20 } },
  { id: 'crisp', name: '또렷하게', p: { smooth: 30, blemish: 45, eyeSharp: 50, eyeBright: 30, browDark: 30, contour: 35, teeth: 30 } },
  { id: 'slim', name: '갸름하게', p: { smooth: 35, blemish: 45, faceWidth: -35, jaw: -30, vline: 40, eyeSize: 15, teeth: 25 } },
];

const look = (id, name, o = {}) => ({ id, name, sat: 1, con: 1, fade: 0, shadow: [0, 0, 0], high: [0, 0, 0], gain: [1, 1, 1], ...o });
export const LOOKS = [
  look('none', '원본'),
  look('clear', '맑게', { sat: 1.08, con: 1.08, shadow: [0, 0, 0.01], high: [0.02, 0.02, 0.02] }),
  look('airy', '화사', { sat: 0.95, con: 0.94, fade: 0.25, shadow: [0.02, 0.02, 0.03], high: [0.05, 0.04, 0.03], gain: [1.03, 1.02, 1] }),
  look('warm', '따뜻', { sat: 1.05, con: 1.02, shadow: [0.02, 0, -0.02], high: [0.04, 0.02, -0.03], gain: [1.04, 1, 0.94] }),
  look('cool', '시원', { sat: 0.98, con: 1.04, shadow: [-0.01, 0, 0.03], high: [-0.02, 0, 0.04], gain: [0.96, 1, 1.05] }),
  look('film', '필름', { sat: 0.9, con: 1.1, fade: 0.35, shadow: [0, 0.02, 0.03], high: [0.04, 0.02, -0.02] }),
  look('vintage', '빈티지', { sat: 0.75, con: 0.95, fade: 0.5, shadow: [0.04, 0.02, -0.01], high: [0.05, 0.03, -0.04], gain: [1.03, 1, 0.92] }),
  look('rose', '로즈', { fade: 0.15, shadow: [0.03, 0, 0.02], high: [0.04, 0, 0.02], gain: [1.03, 0.98, 1] }),
  look('sunset', '노을', { sat: 1.15, con: 1.05, shadow: [0.04, -0.01, 0.02], high: [0.06, 0.02, -0.05], gain: [1.06, 1, 0.92] }),
  look('forest', '숲', { sat: 0.92, con: 1.06, shadow: [-0.01, 0.02, 0], high: [0, 0.02, -0.02], gain: [0.97, 1.02, 0.96] }),
  look('sepia', '세피아', { sat: 0, con: 1.02, fade: 0.2, shadow: [0.03, 0.01, -0.02], high: [0.06, 0.03, -0.04], gain: [1.08, 1, 0.86] }),
  look('mono', '흑백', { sat: 0, con: 1.1 }),
  look('noir', '누아르', { sat: 0, con: 1.35, shadow: [-0.03, -0.03, -0.03] }),
];

export const ASPECTS = [
  { id: 'free', name: '자유', r: 0 }, { id: 'orig', name: '원본', r: -1 }, { id: '1:1', name: '1:1', r: 1 },
  { id: '4:5', name: '4:5', r: 4 / 5 }, { id: '3:4', name: '3:4', r: 3 / 4 }, { id: '2:3', name: '2:3', r: 2 / 3 },
  { id: '9:16', name: '9:16', r: 9 / 16 }, { id: '4:3', name: '4:3', r: 4 / 3 }, { id: '3:2', name: '3:2', r: 3 / 2 }, { id: '16:9', name: '16:9', r: 16 / 9 },
];

export const TOOLS = [
  { id: 'portrait', name: '인물' }, { id: 'adjust', name: '색상' }, { id: 'look', name: '필터' }, { id: 'crop', name: '자르기' },
  { id: 'detail', name: '선명도' }, { id: 'shape', name: '모양' }, { id: 'erase', name: '지우기' }, { id: 'bg', name: '배경' },
];

export const hexRgb = h => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];
