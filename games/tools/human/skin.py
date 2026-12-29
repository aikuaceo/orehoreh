"""Skin weights for the 58-bone rig (on all 19158 vertices of the base mesh, helpers included) and linear blend skinning."""
import numpy as np, os
import mh, rig
from rig import IDX, NAMES, NB
_W = None
def full_weights():
    """(19158, 58) weights from MPFB2, forearm and upper-arm twist split off, at most 4 bones per vertex, symmetric"""
    global _W
    if _W is not None: return _W
    f = mh.CACHE + '/weights58.npy'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__): _W = np.load(f); return _W
    W = np.zeros((19158, NB)); src = mh.weights()
    for b, (i, w) in src.items(): W[i, IDX[b]] = w
    v = mh.shape(muscle=.62, weight=.36, proportions=.75, height=.55); J = lambda c: mh.cube(v, c)
    for s in 'lr':
        S, E, H = J(f'joint-{s}-shoulder'), J(f'joint-{s}-elbow'), J(f'joint-{s}-hand')
        # forearm: 0 at the elbow -> 1 at the wrist
        t = ((v - E) @ (H - E)) / ((H - E) @ (H - E)); k = np.clip((t - .12) / .78, 0, 1); k = k * k * (3 - 2 * k)
        a, b = IDX[f'lowerarm_{s}'], IDX[f'lowerarm_twist_01_{s}']; w = W[:, a].copy(); W[:, a] = w * (1 - k); W[:, b] = w * k
        # upper arm: 1 at the shoulder -> 0 at mid upper arm
        t = ((v - S) @ (E - S)) / ((E - S) @ (E - S)); k = 1 - np.clip((t - .10) / .62, 0, 1); k = k * k * (3 - 2 * k)
        a, b = IDX[f'upperarm_{s}'], IDX[f'upperarm_twist_01_{s}']; w = W[:, a].copy(); W[:, a] = w * (1 - k); W[:, b] = w * k
    W = limit(W); np.save(f, W.astype(np.float32)); _W = np.load(f); return _W
def limit(W, n=4):
    W = np.asarray(W, float).copy(); o = np.argsort(-W, 1)[:, n:]; np.put_along_axis(W, o, 0, 1); W[W < .004] = 0; return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def smooth(W, faces, it=1, k=.5, mask=None):
    """Laplacian smoothing of weights over a mesh (faces: quads or tris)"""
    e = np.concatenate([faces[:, [i, (i + 1) % faces.shape[1]]] for i in range(faces.shape[1])]); e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0); n = len(W); d = np.bincount(e.ravel(), minlength=n).astype(float)
    import scipy.sparse as sp
    A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); W = np.asarray(W, float).copy()
    for _ in range(it):
        a = A @ W; a = a / np.maximum(d, 1)[:, None]; m = (d > 0) if mask is None else ((d > 0) & mask); W[m] = W[m] * (1 - k) + a[m] * k
    return W
def lbs(v, W, M, n=None):
    """v (N,3), W (N,B), M (B,3,4) or (T,B,3,4) -> posed vertices (and normals)"""
    M = np.asarray(M, float); one = M.ndim == 3
    if one: M = M[None]
    A = np.einsum('nb,tbij->tnij', W, M, optimize=True); p = np.einsum('tnij,nj->tni', A[..., :3], v, optimize=True) + A[..., 3]
    if n is not None:
        q = np.einsum('tnij,nj->tni', A[..., :3], n, optimize=True); q /= np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9); return (p[0], q[0]) if one else (p, q)
    return p[0] if one else p
