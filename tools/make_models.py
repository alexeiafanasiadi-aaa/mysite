"""Builds the three demo glTF (.glb) models with embedded PBR materials and textures.

  yurt.glb    Kazakh yurt: lathe-modelled walls + roof (shanyrak opening), procedural felt
              ornament texture (koshkar-muiz-inspired pattern), wooden door
  vase.glb    ceramic vase: revolved spline profile, glaze texture with drip gradient
  planet.glb  low-poly planet: subdivided icosphere, noise displacement, flat-shaded
              per-face colours by height (water / sand / grass / snow) + cone trees
Requires: pip install trimesh numpy pillow
"""
import math
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets" / "models"
rng = np.random.default_rng(3)


def lin(rgba):
    """glTF vertex/face colours are linear — convert sRGB picks so they display as chosen."""
    c = np.asarray(rgba, float)
    c[..., :3] = ((c[..., :3] / 255) ** 2.2) * 255
    return c.round().astype(np.uint8)


def lathe(profile, segments=64):
    """profile: list of (radius, height). Returns mesh with UVs (u=angle, v=profile length)."""
    prof = np.array(profile, float)
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    vcoord = seglen / seglen[-1]
    verts, uvs, faces = [], [], []
    cols = segments + 1
    for i, (r, y) in enumerate(prof):
        for j in range(cols):
            a = 2 * math.pi * j / segments
            verts.append([r * math.cos(a), y, -r * math.sin(a)])
            uvs.append([j / segments, 1 - vcoord[i]])
    for i in range(len(prof) - 1):
        for j in range(segments):
            p = i * cols + j; q = p + cols
            faces += [[p, p + 1, q + 1], [p, q + 1, q]]
    m = trimesh.Trimesh(np.array(verts), np.array(faces), process=False)
    m.fix_normals()
    return m, np.array(uvs)


def textured(mesh, uv, img, rough=0.8, metal=0.0, double=False):
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=img, roughnessFactor=rough,
                                               metallicFactor=metal, doubleSided=double)
    mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=mat)
    return mesh


def felt_texture(base=(232, 220, 196), ink=(170, 40, 30), size=1024):
    img = Image.new("RGB", (size, size // 2), base)
    d = ImageDraw.Draw(img)
    w, h = img.size
    # band of ram-horn-inspired ornament
    band_y = int(h * 0.62)
    d.rectangle([0, band_y - 40, w, band_y + 40], fill=ink)
    step = 64
    for x in range(0, w + step, step):
        for s in (-1, 1):
            d.arc([x - 22, band_y - 22 + s * 0, x + 22, band_y + 22], 200 if s < 0 else 20, 340 if s < 0 else 160, fill=base, width=6)
        d.ellipse([x - 5, band_y - 5, x + 5, band_y + 5], fill=base)
    for y in (band_y - 52, band_y + 52):
        d.line([0, y, w, y], fill=(40, 70, 140), width=6)
    a = np.asarray(img).astype(float)
    a += rng.normal(0, 7, a.shape)  # felt fibre noise
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))


def roof_texture(size=512):
    img = Image.new("RGB", (size, size), (222, 208, 182))
    d = ImageDraw.Draw(img)
    for x in range(0, size, size // 32):  # uyk (roof poles) visible as stripes
        d.line([x, 0, x, size], fill=(196, 178, 150), width=3)
    d.rectangle([0, size - 60, size, size - 30], fill=(40, 70, 140))
    a = np.asarray(img).astype(float) + rng.normal(0, 6, (size, size, 3))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def yurt():
    scene = trimesh.Scene()
    wall, uv = lathe([(1.6, 0.0), (1.6, 1.1)], 72)
    scene.add_geometry(textured(wall, uv, felt_texture(), 0.95, double=True), "walls")
    roof, uv = lathe([(1.68, 1.08), (1.1, 1.65), (0.42, 2.05), (0.36, 2.08)], 72)
    scene.add_geometry(textured(roof, uv, roof_texture(), 0.9, double=True), "roof")
    ring, uv = lathe([(0.42, 2.06), (0.42, 2.14), (0.30, 2.14), (0.30, 2.06), (0.42, 2.06)], 48)
    wood = Image.new("RGB", (64, 64), (120, 72, 38))
    scene.add_geometry(textured(ring, uv, wood, 0.6), "shanyrak")
    door = trimesh.creation.box(extents=[0.7, 0.95, 0.08])
    door.apply_translation([0, 0.475, 1.6])
    door.visual = trimesh.visual.ColorVisuals(door, face_colors=lin([200, 110, 40, 255]))
    scene.add_geometry(door, "door")
    # door frame (painted wood) around the door
    for ext, pos in [([0.1, 1.1, 0.12], [-0.4, 0.55, 1.6]), ([0.1, 1.1, 0.12], [0.4, 0.55, 1.6]), ([0.9, 0.12, 0.12], [0, 1.08, 1.6])]:
        b = trimesh.creation.box(extents=ext); b.apply_translation(pos)
        b.visual = trimesh.visual.ColorVisuals(b, face_colors=lin([150, 40, 30, 255]))
        scene.add_geometry(b)
    # wool rope bands (baskur) wrapped around the wall
    for y in (0.35, 0.95):
        band, uv = lathe([(1.625, y - 0.03), (1.625, y + 0.03)], 72)
        band.visual = trimesh.visual.ColorVisuals(band, face_colors=lin([40, 70, 140, 255]))
        scene.add_geometry(band)
    # shanyrak cross-bars (the crown's wooden lattice)
    for ang in (0, 90):
        bar = trimesh.creation.box(extents=[0.62, 0.035, 0.035])
        bar.apply_transform(trimesh.transformations.rotation_matrix(math.radians(ang), [0, 1, 0]))
        bar.apply_translation([0, 2.12, 0])
        bar.visual = trimesh.visual.ColorVisuals(bar, face_colors=lin([120, 72, 38, 255]))
        scene.add_geometry(bar)
    # patterned rug (tekemet) in front of the door
    rug = trimesh.creation.box(extents=[1.0, 0.02, 0.6]); rug.apply_translation([0, 0.01, 2.15])
    rug.visual = trimesh.visual.ColorVisuals(rug, face_colors=lin([170, 40, 30, 255]))
    scene.add_geometry(rug)
    rug2 = trimesh.creation.box(extents=[0.8, 0.022, 0.4]); rug2.apply_translation([0, 0.012, 2.15])
    rug2.visual = trimesh.visual.ColorVisuals(rug2, face_colors=lin([235, 200, 120, 255]))
    scene.add_geometry(rug2)
    # steppe ground with a few stones
    base = trimesh.creation.cylinder(radius=2.8, height=0.05, sections=64)
    base.apply_translation([0, -0.025, 0])
    base.visual = trimesh.visual.ColorVisuals(base, face_colors=lin([120, 140, 80, 255]))
    scene.add_geometry(base, "ground")
    for _ in range(14):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(1.9, 2.6)
        st = trimesh.creation.icosphere(subdivisions=1, radius=rng.uniform(0.05, 0.12))
        st.apply_scale([1, 0.55, 1]); st.apply_translation([r * math.cos(a), 0.02, r * math.sin(a)])
        st.visual = trimesh.visual.ColorVisuals(st, face_colors=lin([130, 126, 118, 255]))
        scene.add_geometry(st)
    return scene


def glaze_texture(w=512, h=512):
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    top = np.array([24, 60, 120]); bottom = np.array([210, 190, 160])
    drip = 0.35 + 0.08 * np.sin(x * 2 * math.pi * 9) + 0.05 * np.sin(x * 2 * math.pi * 23 + 1)
    t = np.clip((y - drip) / 0.08, 0, 1)[..., None]
    a = top * (1 - t) + bottom * t
    a += 20 * np.sin(y * 80)[..., None] * (1 - t) * 0.3
    a += rng.normal(0, 4, a.shape)
    a = np.flipud(a)  # lathe UVs run base→rim, so flip to put the cobalt glaze at the rim
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def vase():
    ys = np.linspace(0, 2.2, 40)
    r = 0.42 + 0.42 * np.sin(np.clip(ys / 1.6, 0, 1) * math.pi * 0.95) * (ys < 1.6) + (ys >= 1.6) * (0.3 + 0.12 * ((ys - 1.6) / 0.6) ** 2)
    prof = [(0.0, 0.0)] + list(zip(r, ys)) + [(r[-1] - 0.05, 2.2), (r[-1] - 0.06, 1.9)]
    m, uv = lathe(prof, 96)
    m = textured(m, uv, glaze_texture(), rough=0.25, double=True)
    s = trimesh.Scene(); s.add_geometry(m, "vase")
    plinth = trimesh.creation.cylinder(radius=0.95, height=0.12, sections=96)
    plinth.apply_translation([0, -0.06, 0])
    plinth.visual = trimesh.visual.ColorVisuals(plinth, face_colors=lin([60, 52, 46, 255]))
    s.add_geometry(plinth, "plinth")
    return s


def planet():
    ico = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    v = ico.vertices.copy()
    n = np.zeros(len(v))
    for k in range(6):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        n += np.sin(v @ d * (2 + k * 1.3) + rng.uniform(0, 6)) / (k + 1)
    h = (n - n.min()) / (n.max() - n.min())
    hh = np.maximum(h, 0.42)  # sea level flattening
    v *= (0.92 + 0.16 * hh)[:, None]
    m = trimesh.Trimesh(v, ico.faces, process=False)
    fh = hh[m.faces].mean(axis=1)
    cols = np.zeros((len(fh), 4), np.uint8); cols[:, 3] = 255
    cols[fh <= 0.43] = [40, 100, 200, 255]
    cols[(fh > 0.43) & (fh <= 0.5)] = [230, 205, 140, 255]
    cols[(fh > 0.5) & (fh <= 0.75)] = [90, 160, 70, 255]
    cols[(fh > 0.75) & (fh <= 0.88)] = [110, 100, 90, 255]
    cols[fh > 0.88] = [245, 245, 250, 255]
    m.unmerge_vertices()  # one set of vertices per face → crisp flat shading
    m.visual = trimesh.visual.ColorVisuals(m, face_colors=lin(cols))
    s = trimesh.Scene(); s.add_geometry(m, "planet")
    centers = m.triangles_center; normals = m.face_normals
    grass = np.where((fh > 0.53) & (fh < 0.72))[0]
    for idx in rng.choice(grass, 40, replace=False):
        tree = trimesh.creation.cone(radius=0.04, height=0.14, sections=6)
        tree.visual = trimesh.visual.ColorVisuals(tree, face_colors=lin([30, 110, 60, 255]))
        z = np.array([0, 0, 1.0]); nrm = normals[idx]
        T = trimesh.geometry.align_vectors(z, nrm)
        T[:3, 3] = centers[idx]
        tree.apply_transform(T)
        s.add_geometry(tree, f"tree_{idx}")
    # low-poly clouds floating above the surface
    for _ in range(7):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        cloud = None
        for k in range(3):
            puff = trimesh.creation.icosphere(subdivisions=1, radius=rng.uniform(0.07, 0.11))
            off = np.cross(d, [0, 1, 0]); off = off / (np.linalg.norm(off) + 1e-9) * (k - 1) * 0.1
            puff.apply_translation(d * 1.32 + off)
            cloud = puff if cloud is None else trimesh.util.concatenate([cloud, puff])
        cloud.unmerge_vertices()
        cloud.visual = trimesh.visual.ColorVisuals(cloud, face_colors=lin([250, 250, 255, 255]))
        s.add_geometry(cloud)
    # small moon
    moon = trimesh.creation.icosphere(subdivisions=1, radius=0.16); moon.apply_translation([1.9, 0.7, -0.6])
    moon.unmerge_vertices()
    moon.visual = trimesh.visual.ColorVisuals(moon, face_colors=lin([190, 185, 175, 255]))
    s.add_geometry(moon)
    return s


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("yurt", yurt), ("vase", vase), ("planet", planet)]:
        scene = fn()
        scene.export(OUT / f"{name}.glb")
        print(name, (OUT / f"{name}.glb").stat().st_size // 1024, "KB")
