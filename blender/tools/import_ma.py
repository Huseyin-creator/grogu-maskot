"""Minimal Maya ASCII (.ma) mesh importer for Blender.

Parses transforms (t/r/s/ro/pivots/shear, parent hierarchy), polygon meshes
(.vt/.pt/.ed/.fc with mu UVs, .uvst[0].uvsp), shading-engine membership and the
base-colour texture of each material. Meshes whose data lives in construction
history are evaluated by walking the DG back to a stored shape and replaying
the supported nodes (polyMirror, polySeparate, pass-through nodes such as
groupParts/createColorSet). Cameras, lights and xgen nodes are skipped.

Use as a module (``import import_ma``) or headless:

    blender -b --python import_ma.py -- --ma scene.ma [--tex-root DIR ...]
            [--save out.blend] [--stats stats.json]

The parser (everything above ``build_blender``) is pure Python + numpy and
does not need bpy.
"""

import json
import math
import os
import re
import sys
import time

import numpy as np

# --------------------------------------------------------------------------
# Tokenising / parsing
# --------------------------------------------------------------------------

_TOKEN_RE = re.compile(rb'"(?:[^"\\]|\\.)*"|;|[^\s";]+')

# Node types whose setAttr statements we keep. Everything else only records
# its type (cheap) so connections can be classified.
_KEEP_ATTRS = {
    "transform", "mesh", "polyMirror", "polySeparate", "groupParts",
    "shadingEngine", "aiStandardSurface", "lambert", "phong", "blinn",
    "phongE", "surfaceShader", "standardSurface", "file", "joint",
}
KEEP_NORMALS = False     # keep stored .n face-vertex normals (diagnostics only)


class Node:
    __slots__ = ("name", "type", "parent", "attrs", "bulk")

    def __init__(self, name, ntype, parent):
        self.name = name
        self.type = ntype
        self.parent = parent
        self.attrs = {}          # attr -> (type or None, [value tokens])
        self.bulk = {}           # mesh bulk attr -> list of (start, end, tokens)


class MayaScene:
    def __init__(self):
        self.nodes = {}          # unique name -> Node
        self.order = []
        self.conns = []          # (src_node, src_attr, dst_node, dst_attr)
        self.conns_in = {}       # dst_node -> list of (dst_attr, src_node, src_attr)
        self.conns_out = {}      # src_node -> list of (src_attr, dst_node, dst_attr)
        self.notes = []

    # -- helpers ---------------------------------------------------------
    def inputs(self, node, attr_prefix=None):
        out = []
        for dattr, snode, sattr in self.conns_in.get(node, ()):
            if attr_prefix is None or dattr == attr_prefix or dattr.startswith(attr_prefix + "[") \
                    or dattr.startswith(attr_prefix + "."):
                out.append((dattr, snode, sattr))
        return out

    def attr(self, node, name, default=None):
        n = self.nodes.get(node)
        if n is None or name not in n.attrs:
            return default
        return n.attrs[name]


def _unq(tok):
    if tok[:1] == b'"':
        return tok[1:-1].decode("utf-8", "replace").replace('\\"', '"')
    return tok.decode("utf-8", "replace")


def _short(name):
    """Last DAG path component ("|a|b" -> "b")."""
    return name.rsplit("|", 1)[-1]


def parse_ma(path, log=print):
    t0 = time.time()
    with open(path, "rb") as fh:
        data = fh.read()
    scene = MayaScene()
    cur = None
    stmt = []
    for m in _TOKEN_RE.finditer(data):
        tok = m.group(0)
        if tok != b";":
            stmt.append(tok)
            continue
        if not stmt:
            continue
        head = stmt[0]
        if head == b"createNode":
            cur = _create_node(scene, stmt)
        elif head == b"setAttr":
            if cur is not None and cur.type in _KEEP_ATTRS:
                _set_attr(cur, stmt)
        elif head == b"connectAttr":
            _connect(scene, stmt)
        elif head == b"select":
            # "select -ne :name;" makes following setAttrs target an existing node
            names = [_unq(t) for t in stmt[1:] if not t.startswith(b"-")]
            cur = scene.nodes.get(names[-1].lstrip(":")) if names else None
        elif head == b"parent":
            scene.notes.append("ignored 'parent' statement: " + " ".join(_unq(t) for t in stmt[:8]))
        stmt = []
    log("parsed %s: %d nodes, %d connections in %.1fs" % (
        os.path.basename(path), len(scene.nodes), len(scene.conns), time.time() - t0))
    return scene


def _create_node(scene, stmt):
    ntype = _unq(stmt[1])
    name = parent = None
    i = 2
    while i < len(stmt):
        t = stmt[i]
        if t in (b"-n", b"-name"):
            name = _unq(stmt[i + 1]); i += 2
        elif t in (b"-p", b"-parent"):
            parent = _unq(stmt[i + 1]); i += 2
        else:
            i += 1
    if name is None:
        name = "%s%d" % (ntype, len(scene.order))
    key = name
    if key in scene.nodes:             # non-unique short name: qualify with parent
        key = "%s|%s" % (parent or "", name)
    node = Node(key, ntype, parent)
    scene.nodes[key] = node
    scene.order.append(key)
    return node


_RANGE_RE = re.compile(r"^(.*)\[(\d+)(?::(\d+))?\]$")


def _set_attr(node, stmt):
    i = 1
    while i < len(stmt) and stmt[i][:1] != b'"':
        i += 1                          # skip flags (-k, -s N, -l, -av ...)
    if i >= len(stmt):
        return
    aname = _unq(stmt[i]).lstrip(".")
    rest = stmt[i + 1:]
    atype = None
    if rest[:1] == [b"-type"]:
        atype = _unq(rest[1])
        rest = rest[2:]
    if node.type == "mesh":
        m = _RANGE_RE.match(aname)
        if m:
            base = m.group(1)
            key = {"vt": "vt", "pt": "pt", "ed": "ed", "fc": "fc", "uvst[0].uvsp": "uvsp",
                   "n": "n" if KEEP_NORMALS else None}.get(base, "?")
            if key is None:
                return                  # stored normals: not needed
            if key != "?":
                a = int(m.group(2))
                b = int(m.group(3)) if m.group(3) is not None else a
                node.bulk.setdefault(key, []).append((a, b, rest))
                return
    node.attrs[aname] = (atype, [_unq(t) for t in rest])


def _split_plug(plug):
    plug = plug.lstrip(":")
    # node names can contain ':' (namespaces) but never '.'
    idx = plug.find(".")
    if idx < 0:
        return plug, ""
    return plug[:idx], plug[idx + 1:]


def _connect(scene, stmt):
    plugs = [_unq(t) for t in stmt[1:] if t[:1] == b'"']
    if len(plugs) < 2:
        return
    sn, sa = _split_plug(plugs[0])
    dn, da = _split_plug(plugs[1])
    scene.conns.append((sn, sa, dn, da))
    scene.conns_in.setdefault(dn, []).append((da, sn, sa))
    scene.conns_out.setdefault(sn, []).append((sa, dn, da))


# --------------------------------------------------------------------------
# Attribute helpers
# --------------------------------------------------------------------------

def _floats(scene, node, name, n, default):
    v = scene.attr(node, name)
    if v is None:
        return list(default)
    try:
        vals = [float(x) for x in v[1][:n]]
    except ValueError:
        return list(default)
    return vals if len(vals) == n else list(default)


def _bool(scene, node, name, default=False):
    v = scene.attr(node, name)
    if v is None or not v[1]:
        return default
    return v[1][0] in ("yes", "true", "1", "on")


def _int(scene, node, name, default=0):
    v = scene.attr(node, name)
    try:
        return int(float(v[1][0]))
    except (TypeError, IndexError, ValueError):
        return default


# --------------------------------------------------------------------------
# Matrices (Maya row-vector convention: p' = p @ M)
# --------------------------------------------------------------------------

def _T(v):
    m = np.eye(4); m[3, :3] = v; return m


def _S(v):
    return np.diag([v[0], v[1], v[2], 1.0])


def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, s, 0], [0, -s, c, 0], [0, 0, 0, 1]], float)


def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, -s, 0], [0, 1, 0, 0], [s, 0, c, 0], [0, 0, 0, 1]], float)


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, s, 0, 0], [-s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)


_RO = ["xyz", "yzx", "zxy", "xzy", "yxz", "zyx"]


def _rot(deg, order):
    r = [math.radians(a) for a in deg]
    f = {"x": _rx(r[0]), "y": _ry(r[1]), "z": _rz(r[2])}
    m = np.eye(4)
    for ax in _RO[order]:
        m = m @ f[ax]
    return m


def local_matrix(scene, name):
    t = _floats(scene, name, "t", 3, (0, 0, 0))
    r = _floats(scene, name, "r", 3, (0, 0, 0))
    s = _floats(scene, name, "s", 3, (1, 1, 1))
    sh = _floats(scene, name, "sh", 3, (0, 0, 0))
    ra = _floats(scene, name, "ra", 3, (0, 0, 0))
    rp = _floats(scene, name, "rp", 3, (0, 0, 0))
    sp = _floats(scene, name, "sp", 3, (0, 0, 0))
    rpt = _floats(scene, name, "rpt", 3, (0, 0, 0))
    spt = _floats(scene, name, "spt", 3, (0, 0, 0))
    ro = _int(scene, name, "ro", 0)
    shm = np.eye(4)
    shm[1, 0], shm[2, 0], shm[2, 1] = sh[0], sh[1], sh[2]
    jo = None
    if scene.nodes[name].type == "joint":
        jo = _floats(scene, name, "jo", 3, (0, 0, 0))
    m = (_T(-np.array(sp)) @ _S(s) @ shm @ _T(sp) @ _T(spt) @ _T(-np.array(rp))
         @ _rot(ra, 0) @ _rot(r, ro) @ (_rot(jo, 0) if jo else np.eye(4))
         @ _T(rp) @ _T(rpt) @ _T(t))
    return m


def _resolve_parent(scene, pname):
    if pname is None:
        return None
    if pname in scene.nodes:
        return pname
    short = _short(pname)
    if short in scene.nodes:
        return short
    for k in scene.nodes:
        if k.endswith("|" + short):
            return k
    return None


def world_matrix(scene, name):
    m = np.eye(4)
    seen = set()
    while name is not None and name not in seen:
        seen.add(name)
        node = scene.nodes[name]
        if node.type in ("transform", "joint"):
            m = m @ local_matrix(scene, name)
        name = _resolve_parent(scene, node.parent)
    return m


def dag_visible(scene, name):
    seen = set()
    while name is not None and name not in seen:
        seen.add(name)
        v = scene.attr(name, "v")
        if v is not None and v[1] and v[1][0] in ("no", "false", "0", "off"):
            return False
        name = _resolve_parent(scene, scene.nodes[name].parent)
    return True


# --------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------

class Geo:
    """verts (N,3) float; faces: list of vertex-index lists; face_uvs: list of
    uv-index lists or None; uvs (M,2); hard_edges: set of (a,b) sorted pairs."""

    def __init__(self, verts, faces, uvs=None, face_uvs=None, hard_edges=None):
        self.verts = np.asarray(verts, float).reshape(-1, 3)
        self.faces = faces
        self.uvs = np.zeros((0, 2)) if uvs is None else np.asarray(uvs, float).reshape(-1, 2)
        self.face_uvs = face_uvs
        self.hard_edges = hard_edges or set()
        self.ops = []

    def copy(self):
        g = Geo(self.verts.copy(), [list(f) for f in self.faces], self.uvs.copy(),
                None if self.face_uvs is None else [list(f) for f in self.face_uvs],
                set(self.hard_edges))
        g.ops = list(self.ops)
        return g


def _fill(arr_len, width, chunks):
    out = np.zeros((arr_len, width))
    for a, b, toks in chunks:
        vals = np.array([float(x) for x in toks[: (b - a + 1) * width]], float)
        n = len(vals) // width
        out[a:a + n] = vals[: n * width].reshape(n, width)
    return out


def _bulk_len(chunks, width):
    hi = -1
    for a, b, toks in chunks:
        hi = max(hi, b)
    return hi + 1


def mesh_has_data(node):
    return "vt" in node.bulk and "fc" in node.bulk


def read_mesh(scene, name, apply_tweaks=True):
    node = scene.nodes[name]
    nv = _bulk_len(node.bulk["vt"], 3)
    verts = _fill(nv, 3, node.bulk["vt"])
    if apply_tweaks and "pt" in node.bulk:
        pt = _fill(max(nv, _bulk_len(node.bulk["pt"], 3)), 3, node.bulk["pt"])
        verts += pt[:nv]
    edges = []
    for a, b, toks in sorted(node.bulk.get("ed", []), key=lambda c: c[0]):
        vals = [int(float(x)) for x in toks]
        for i in range(0, len(vals) - 2, 3):
            edges.append((vals[i], vals[i + 1], vals[i + 2]))
    uvs = None
    if "uvsp" in node.bulk:
        uvs = _fill(_bulk_len(node.bulk["uvsp"], 2), 2, node.bulk["uvsp"])
    faces, face_uvs, holes = [], [], 0
    have_uv = uvs is not None
    for a, b, toks in sorted(node.bulk["fc"], key=lambda c: c[0]):
        i, n = 0, len(toks)
        while i < n:
            kw = toks[i]
            if kw == b"f":
                cnt = int(toks[i + 1])
                es = [int(x) for x in toks[i + 2:i + 2 + cnt]]
                vs = []
                for e in es:
                    if e >= 0:
                        vs.append(edges[e][0])
                    else:
                        vs.append(edges[-e - 1][1])
                faces.append(vs)
                face_uvs.append(None)
                i += 2 + cnt
            elif kw == b"h":
                cnt = int(toks[i + 1]); holes += 1; i += 2 + cnt
            elif kw in (b"mu", b"mc"):
                uvset = int(toks[i + 1]); cnt = int(toks[i + 2])
                ids = [int(x) for x in toks[i + 3:i + 3 + cnt]]
                if kw == b"mu" and uvset == 0 and faces and face_uvs[-1] is None \
                        and cnt == len(faces[-1]):
                    face_uvs[-1] = ids
                i += 3 + cnt
            elif kw == b"fc":
                cnt = int(toks[i + 1]); i += 2 + cnt
            else:
                raise ValueError("unknown polyFaces token %r in %s" % (kw, name))
    if holes:
        scene.notes.append("%s: %d face holes ignored" % (name, holes))
    if not have_uv or any(f is None for f in face_uvs):
        face_uvs = None if not have_uv else [f if f is not None else [0] * len(faces[k])
                                              for k, f in enumerate(face_uvs)]
    hard = {(min(e[0], e[1]), max(e[0], e[1])) for e in edges if e[2] == 0}
    return Geo(verts, faces, uvs, face_uvs, hard)


def _apply_mirror(scene, mnode, g):
    """polyMirror: transform by .ix to world, cut at plane, reflect, merge, back."""
    ix = _floats(scene, mnode, "ix", 16, np.eye(4).flatten())
    IX = np.array(ix, float).reshape(4, 4)
    axis = _int(scene, mnode, "a", 0)
    mirror_axis = _int(scene, mnode, "ma", 2)          # 0 bbox, 1 object, 2 world
    pc = _floats(scene, mnode, "pc", 3, (0, 0, 0))
    sp = _floats(scene, mnode, "sp", 3, (0, 0, 0))
    hom = np.c_[g.verts, np.ones(len(g.verts))]
    w = (hom @ IX)[:, :3]
    if mirror_axis == 2:
        c = pc[axis]
    elif mirror_axis == 1:
        c = (np.array(sp + [1.0]) @ IX)[axis]
    else:
        c = 0.5 * (w[:, axis].min() + w[:, axis].max())
    d = w[:, axis] - c
    thr = _floats(scene, mnode, "mt", 1, (0.001,))[0] if _int(scene, mnode, "mtt", 0) == 1 \
        else 1e-4 * max(1e-9, float(np.ptp(w, axis=0).max()))
    faces, fuv = g.faces, g.face_uvs
    if _bool(scene, mnode, "cm"):
        cent = np.array([d[f].mean() for f in faces])
        side = 1.0 if (cent > 0).sum() >= (cent < 0).sum() else -1.0
        keep = [k for k in range(len(faces)) if cent[k] * side >= -thr]
        faces = [faces[k] for k in keep]
        if fuv is not None:
            fuv = [fuv[k] for k in keep]
    used = sorted({v for f in faces for v in f})
    remap = {v: i for i, v in enumerate(used)}
    w = w[used]
    d = d[used]
    faces = [[remap[v] for v in f] for f in faces]
    n = len(w)
    mw = w.copy()
    mw[:, axis] = 2 * c - mw[:, axis]
    on_plane = np.abs(d) <= thr
    mid = np.arange(n) + n
    mid[on_plane] = np.nonzero(on_plane)[0]
    new_faces = [[int(mid[v]) for v in reversed(f)] for f in faces]
    allw = np.vstack([w, mw])
    out_faces = faces + new_faces
    out_fuv = None
    if fuv is not None:
        out_fuv = list(fuv) + [list(reversed(f)) for f in fuv]
    # drop unused mirrored vertices (merged ones) by compacting
    used2 = sorted({v for f in out_faces for v in f})
    remap2 = {v: i for i, v in enumerate(used2)}
    allw = allw[used2]
    out_faces = [[remap2[v] for v in f] for f in out_faces]
    back = (np.c_[allw, np.ones(len(allw))] @ np.linalg.inv(IX))[:, :3]
    hard = set()
    for a, b in g.hard_edges:
        if a in remap and b in remap:
            a2, b2 = remap2[remap[a]], remap2[remap[b]]
            hard.add((min(a2, b2), max(a2, b2)))
            ma_, mb_ = remap2[int(mid[remap[a]])], remap2[int(mid[remap[b]])]
            hard.add((min(ma_, mb_), max(ma_, mb_)))
    out = Geo(back, out_faces, g.uvs, out_fuv, hard)
    fnf = _int(scene, mnode, "fnf", -1)
    out.ops = g.ops + ["polyMirror(%s: plane %s=%.4f, kept %d faces, out %d faces, merged %d verts%s)" % (
        mnode, "xyz"[axis], c, len(faces), len(out_faces), int(on_plane.sum()),
        "" if fnf <= 0 else ", expected %d faces (2*fnf) -> %s" % (
            2 * fnf, "OK" if 2 * fnf == len(out_faces) else "MISMATCH"))]
    return out


def _shells(g):
    parent = list(range(len(g.verts)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for f in g.faces:
        r0 = find(f[0])
        for v in f[1:]:
            r = find(v)
            if r != r0:
                parent[r] = r0
    shells, order = {}, []
    for k, f in enumerate(g.faces):
        r = find(f[0])
        if r not in shells:
            shells[r] = []
            order.append(r)
        shells[r].append(k)
    return [shells[r] for r in order]


def _subset(g, face_ids, note):
    faces = [g.faces[k] for k in face_ids]
    used = sorted({v for f in faces for v in f})
    remap = {v: i for i, v in enumerate(used)}
    out = Geo(g.verts[used], [[remap[v] for v in f] for f in faces], g.uvs,
              None if g.face_uvs is None else [g.face_uvs[k] for k in face_ids],
              {(remap[a], remap[b]) for a, b in g.hard_edges if a in remap and b in remap})
    out.ops = g.ops + [note]
    return out


_PASS_INPUTS = ("ip", "ig", "i", "inMesh", "inputPolymesh", "input", "inputGeometry")


def evaluate_shape(scene, shape, apply_tweaks=True, _depth=0):
    """Return Geo for a mesh shape, evaluating construction history if needed."""
    if _depth > 40:
        raise RuntimeError("history too deep at " + shape)
    node = scene.nodes[shape]
    ins = scene.inputs(shape, "i")
    if ins:
        try:
            g = evaluate_plug(scene, ins[0][1], ins[0][2], _depth + 1)
            if apply_tweaks and "pt" in node.bulk:
                pt = _fill(max(len(g.verts), _bulk_len(node.bulk["pt"], 3)), 3, node.bulk["pt"])
                if _bulk_len(node.bulk["pt"], 3) <= len(g.verts):
                    g = g.copy()
                    g.verts = g.verts + pt[:len(g.verts)]
                    g.ops.append("tweaks(%s: %d .pt, max |d| %.4f)" % (
                        shape, _bulk_len(node.bulk["pt"], 3), float(np.abs(pt).max())))
                else:
                    g.ops.append("tweaks(%s) SKIPPED: %d .pt > %d verts" % (
                        shape, _bulk_len(node.bulk["pt"], 3), len(g.verts)))
            return g
        except Exception as exc:                       # fall back to stored data
            if not mesh_has_data(node):
                raise
            scene.notes.append("%s: history failed (%s), using stored mesh" % (shape, exc))
    if not mesh_has_data(node):
        raise RuntimeError("mesh %s has no stored data and no input" % shape)
    g = read_mesh(scene, shape, apply_tweaks)
    g.ops = ["stored(%s)" % shape]
    return g


def evaluate_plug(scene, nname, attr, depth=0):
    node = scene.nodes.get(nname)
    if node is None:
        raise RuntimeError("missing node " + nname)
    t = node.type
    if t == "mesh":
        return evaluate_shape(scene, nname, True, depth)
    src = None
    for a in _PASS_INPUTS:
        ins = scene.inputs(nname, a)
        if ins:
            src = ins[0]
            break
    if src is None:
        raise RuntimeError("no geometry input on %s (%s)" % (nname, t))
    g = evaluate_plug(scene, src[1], src[2], depth + 1)
    if t == "polyMirror":
        return _apply_mirror(scene, nname, g)
    if t == "polySeparate":
        m = re.match(r"out(?:put)?\[(\d+)\]", attr)
        idx = int(m.group(1)) if m else 0
        shells = _shells(g)
        if idx >= len(shells):
            raise RuntimeError("%s has %d shells, asked %d" % (nname, len(shells), idx))
        return _subset(g, shells[idx], "polySeparate(%s out[%d] of %d shells, %d faces)" % (
            nname, idx, len(shells), len(shells[idx])))
    if t in ("groupParts", "createColorSet", "polyColorPerVertex", "groupId", "polyTweakUV"):
        return g
    g = g.copy()
    g.ops.append("PASSTHROUGH(%s %s: not replayed)" % (t, nname))
    return g


# --------------------------------------------------------------------------
# Shading
# --------------------------------------------------------------------------

_COLOR_ATTRS = {"aiStandardSurface": ("base_color", "baseColor", "bc"),
                "standardSurface": ("baseColor", "bc"),
                "lambert": ("c", "color"), "phong": ("c", "color"),
                "blinn": ("c", "color"), "phongE": ("c", "color"),
                "surfaceShader": ("oc", "outColor")}


def shape_shading(scene, shape):
    """List of (shadingEngine, face component list or None)."""
    res = []
    for sattr, dnode, dattr in scene.conns_out.get(shape, ()):
        if not (dattr.startswith("dsm") or dattr.startswith("dagSetMembers")):
            continue
        if scene.nodes.get(dnode) is None or scene.nodes[dnode].type != "shadingEngine":
            continue
        comps = None
        m = re.match(r"iog(?:\[\d+\])?\.og\[(\d+)\]$", sattr)
        if m:
            gcl = scene.attr(shape, "iog[0].og[%s].gcl" % m.group(1))
            if gcl is not None:
                comps = gcl[1][1:]
        res.append((dnode, comps))
    return res


def _faces_from_components(comps, nfaces):
    out = set()
    for c in comps:
        m = re.match(r"f\[(\d+|\*)(?::(\d+))?\]", c)
        if not m:
            continue
        if m.group(1) == "*":
            return set(range(nfaces))
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        out.update(range(a, min(b, nfaces - 1) + 1))
    return out


def sg_material(scene, sg):
    for dattr, snode, sattr in scene.inputs(sg, "ss"):
        return snode
    for dattr, snode, sattr in scene.inputs(sg, "surfaceShader"):
        return snode
    return None


def material_info(scene, mat):
    """dict(type, color(rgb), texture(path or None), via(list))."""
    n = scene.nodes.get(mat)
    info = {"material": mat, "type": n.type if n else None, "color": None,
            "texture": None, "via": []}
    if n is None:
        return info
    attrs = _COLOR_ATTRS.get(n.type, ("base_color", "c"))
    for a in attrs:
        v = scene.attr(mat, a)
        if v is not None and len(v[1]) >= 3:
            try:
                info["color"] = [float(x) for x in v[1][:3]]
            except ValueError:
                pass
            break
    if info["color"] is None:
        info["color"] = [0.8, 0.8, 0.8] if n.type in ("aiStandardSurface", "standardSurface") \
            else [0.5, 0.5, 0.5]
    for a in attrs:
        ins = scene.inputs(mat, a)
        if ins:
            tex, via = _find_file(scene, ins[0][1], 4)
            info["texture"], info["via"] = tex, via
            break
    return info


def _find_file(scene, node, hops):
    n = scene.nodes.get(node)
    if n is None or hops < 0:
        return None, []
    if n.type == "file":
        v = scene.attr(node, "ftn")
        return (v[1][0] if v and v[1] else None), [node]
    for dattr, snode, sattr in scene.conns_in.get(node, ()):
        if snode.startswith("place2d") or scene.nodes.get(snode) is None:
            continue
        if scene.nodes[snode].type in ("place2dTexture", "place3dTexture"):
            continue
        tex, via = _find_file(scene, snode, hops - 1)
        if tex:
            return tex, [node] + via
    return None, [node]


def resolve_texture(path, roots):
    if not path:
        return None
    parts = re.split(r"[\\/]+", path)
    stems = []
    for k in range(len(parts)):
        stems.append(os.path.join(*parts[k:]))
    for root in roots:
        for rel in stems:
            base, ext = os.path.splitext(rel)
            for e in [ext, ".png", ".tif", ".tiff", ".jpg", ".jpeg", ".exr", ".tga"]:
                p = os.path.join(root, base + e)
                if os.path.isfile(p):
                    return p
    return None


# --------------------------------------------------------------------------
# Scene description (pure python)
# --------------------------------------------------------------------------

_SKIP_TYPES_PREFIX = ("xgm",)


def _touches_xgen(scene, name):
    for lst in (scene.conns_out.get(name, ()), ):
        for sattr, dnode, dattr in lst:
            n = scene.nodes.get(dnode)
            if n is not None and n.type.startswith(_SKIP_TYPES_PREFIX):
                return True
    for dattr, snode, sattr in scene.conns_in.get(name, ()):
        n = scene.nodes.get(snode)
        if n is not None and n.type.startswith(_SKIP_TYPES_PREFIX):
            return True
    return False


def collect_meshes(scene, include_hidden=False, log=print):
    """Return list of dicts describing renderable meshes."""
    out = []
    for name in scene.order:
        node = scene.nodes[name]
        if node.type != "mesh":
            continue
        entry = {"shape": name, "transform": _resolve_parent(scene, node.parent),
                 "skipped": None}
        if _bool(scene, name, "io"):
            continue                                   # intermediate objects: history only
        if _touches_xgen(scene, name) or _touches_xgen(scene, _short(node.parent or "")):
            entry["skipped"] = "xgen scalp/guide"
        elif not include_hidden and not dag_visible(scene, name):
            entry["skipped"] = "hidden"
        if entry["skipped"] is None:
            try:
                entry["geo"] = evaluate_shape(scene, name)
            except Exception as exc:
                entry["skipped"] = "unrecoverable: %s" % exc
        out.append(entry)
        log("  %-34s %s" % (name, entry["skipped"] or "ok %d v / %d f  [%s]" % (
            len(entry["geo"].verts), len(entry["geo"].faces), " > ".join(entry["geo"].ops))))
    return out


# --------------------------------------------------------------------------
# Blender side
# --------------------------------------------------------------------------

# Maya Y-up centimetres -> Blender Z-up metres
_AXIS = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)


def build_blender(scene, meshes, tex_roots=(), unit_scale=0.01, collection_name="maya_import",
                  log=print, load_textures=True):
    import bpy
    coll = bpy.data.collections.new(collection_name)
    bpy.context.scene.collection.children.link(coll)
    mat_cache = {}
    results = []
    conv = _AXIS * 1.0
    conv[:3, :3] *= unit_scale
    for e in meshes:
        if e.get("skipped"):
            continue
        g = e["geo"]
        tname = _short(e["transform"] or e["shape"])
        W = world_matrix(scene, e["transform"]) if e["transform"] else np.eye(4)
        Mrow = W @ conv                                 # row-vector convention
        me = bpy.data.meshes.new(tname)
        nv = len(g.verts)
        loop_counts = np.array([len(f) for f in g.faces], np.int32)
        loop_starts = np.zeros(len(g.faces), np.int32)
        if len(g.faces):
            loop_starts[1:] = np.cumsum(loop_counts)[:-1]
        loop_verts = np.fromiter((v for f in g.faces for v in f), np.int32, int(loop_counts.sum()))
        me.vertices.add(nv)
        me.vertices.foreach_set("co", g.verts.astype(np.float32).ravel())
        me.loops.add(len(loop_verts))
        me.loops.foreach_set("vertex_index", loop_verts)
        me.polygons.add(len(g.faces))
        me.polygons.foreach_set("loop_start", loop_starts)
        if g.face_uvs is not None and len(g.uvs):
            uvl = me.uv_layers.new(name="UVMap")
            idx = np.fromiter((u for f in g.face_uvs for u in f), np.int64, len(loop_verts))
            idx = np.clip(idx, 0, len(g.uvs) - 1)
            uvl.data.foreach_set("uv", g.uvs[idx].astype(np.float32).ravel())
        me.update(calc_edges=True)
        bad = me.validate(verbose=False)
        me.shade_smooth()
        if g.hard_edges:
            try:
                attr = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
                ev = np.zeros(len(me.edges) * 2, np.int32)
                me.edges.foreach_get("vertices", ev)
                ev = ev.reshape(-1, 2)
                vals = np.array([(min(a, b), max(a, b)) in g.hard_edges for a, b in ev], bool)
                attr.data.foreach_set("value", vals)
            except Exception as exc:
                scene.notes.append("%s: sharp edges not set (%s)" % (tname, exc))
        ob = bpy.data.objects.new(tname, me)
        coll.objects.link(ob)
        import mathutils
        ob.matrix_world = mathutils.Matrix(Mrow.T.tolist())
        ob["maya_shape"] = e["shape"]
        ob["maya_history"] = " > ".join(g.ops)
        # materials
        assigns = shape_shading(scene, e["shape"])
        infos = []
        face_mat = np.zeros(len(g.faces), np.int32)
        for slot, (sg, comps) in enumerate(assigns):
            mat = sg_material(scene, sg)
            key = mat or sg
            if key not in mat_cache:
                info = material_info(scene, mat) if mat else {
                    "material": sg, "type": None, "color": [0.5, 0.5, 0.5], "texture": None, "via": []}
                info["texture_file"] = resolve_texture(info["texture"], tex_roots)
                mat_cache[key] = (_make_material(bpy, key, info, load_textures), info)
            bmat, info = mat_cache[key]
            me.materials.append(bmat)
            infos.append(info)
            if comps:
                ids = _faces_from_components(comps, len(g.faces))
                for k in ids:
                    face_mat[k] = slot
        if len(assigns) > 1:
            me.polygons.foreach_set("material_index", face_mat)
        results.append({"object": ob.name, "shape": e["shape"], "verts": nv,
                        "faces": len(g.faces), "history": g.ops, "validate_fixed": bool(bad),
                        "materials": [{"name": i["material"], "type": i["type"],
                                       "texture_ref": i["texture"],
                                       "texture_file": i.get("texture_file"),
                                       "flat_color": i["color"]} for i in infos]})
    return coll, results


def _make_material(bpy, name, info, load_textures):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = list(info["color"]) + [1.0]
    bsdf.inputs["Base Color"].default_value = col
    m.diffuse_color = col
    m["maya_material"] = info["material"]
    path = info.get("texture_file")
    if path and load_textures:
        try:
            img = bpy.data.images.load(path, check_existing=True)
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            tex.location = (-400, 200)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            m["base_color_texture"] = path
        except Exception as exc:
            info["texture_error"] = str(exc)
    return m


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _argv():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ma", required=True)
    ap.add_argument("--tex-root", action="append", default=[])
    ap.add_argument("--save")
    ap.add_argument("--stats")
    ap.add_argument("--include-hidden", action="store_true")
    ap.add_argument("--no-blender", action="store_true", help="parse/evaluate only")
    a = ap.parse_args(_argv() if argv is None else argv)
    scene = parse_ma(a.ma)
    meshes = collect_meshes(scene, a.include_hidden)
    stats = {"file": a.ma, "meshes": [], "notes": scene.notes}
    if not a.no_blender:
        import bpy
        if a.save:
            bpy.ops.wm.read_factory_settings(use_empty=True)
        coll, res = build_blender(scene, meshes, a.tex_root)
        stats["objects"] = res
        if a.save:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    for e in meshes:
        stats["meshes"].append({"shape": e["shape"], "transform": e["transform"],
                                "skipped": e["skipped"],
                                "verts": len(e["geo"].verts) if "geo" in e else None,
                                "faces": len(e["geo"].faces) if "geo" in e else None})
    if a.stats:
        with open(a.stats, "w") as fh:
            json.dump(stats, fh, indent=1)
    return scene, meshes, stats


if __name__ == "__main__":
    main()
