const f = () => null; export const audio = new Proxy({}, {get: (t, k) => k in t ? t[k] : f, set: (t, k, v) => (t[k] = v, true)}); export default audio;
