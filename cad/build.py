"""Build the BPJ-1 exterior model from the design files.

    python3 -m bpj            # writes design/bpj1_results.json
    python3 cad/build.py      # writes cad/out/*.step, *.stl and docs/img/*.png
    python3 -m bpj.hybrid && python3 cad/build.py bpj1h     # four-engine variant
    python3 -m bpj.hybrid design/bpj2h.json && python3 -m bpj.gear && python3 cad/build.py bpj2h

Outer shape only (mm in STEP/STL). No internal structure. X aft, Y right, Z up; origin at the nose.
"""
import json, math, os, sys
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from bpj import geom
FT = 304.8
NAME = sys.argv[1] if len(sys.argv) > 1 else "bpj1"
d = geom.load(f"{ROOT}/design/{NAME}.json"); r = json.load(open(f"{ROOT}/design/{NAME}_results.json"))
f, w, g = d["fuselage"], geom.wing(d), r["geometry_ft"]; R = f["dia_ft"] / 2; L = f["length_ft"]
V3 = cq.Vector

def airfoil(chord, tc, n=28, camber=0.015):
    """Closed section points (x, z) from trailing edge over the top; thin blunt trailing edge."""
    t = lambda x: 5 * tc * (.2969 * math.sqrt(x) - .1260 * x - .3516 * x ** 2 + .2843 * x ** 3 - .1005 * x ** 4)
    c = lambda x: camber * (1 - (2 * x - 0.9) ** 2 / 1.21)
    xs = [(1 + math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    return [(x * chord, (c(x) + t(x)) * chord) for x in xs], [(x * chord, (c(x) - t(x)) * chord) for x in reversed(xs)]

def section(chord, tc, place, camber=.015):
    up, lo = airfoil(chord, tc, camber=camber); P = lambda q: V3(*[a * FT for a in place(*q)])
    a, b = [P(q) for q in up], [P(q) for q in lo]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(a), cq.Edge.makeSpline(b), cq.Edge.makeLine(b[-1], a[0])])

def loft(ws, ruled=True): return cq.Workplane(obj=cq.Solid.makeLoft(ws, ruled))

def half_surface(s, x0, z0, dih, side, camber, y0=0.0, twist=(0, 0)):
    def at(y, tw):
        ca, sa = math.cos(math.radians(tw)), math.sin(math.radians(tw)); c = s.chord(y)
        return lambda x, z: (x0 + y * s.tan_le + .25 * c + (x - .25 * c) * ca + z * sa, side * y, z0 + y * math.tan(math.radians(dih)) + z * ca - (x - .25 * c) * sa)
    tc = lambda y: s.tc_root + (s.tc_tip - s.tc_root) * y / s.semi
    return loft([section(s.chord(y), tc(y), at(y, twist[0] + (twist[1] - twist[0]) * y / s.semi), camber) for y in (y0, s.semi)])

def fuselage(extra=0.0, x0=0.06, x1=None):
    x1 = x1 or L; n1, n2 = f["nose_ft"], f["nose_ft"] + f["cabin_ft"]
    xs = [x0] + [n1 * k for k in (.04, .1, .2, .33, .5, .7, .87)] + [n1 + f["cabin_ft"] * k for k in (.0, .33, .67, 1)] + [n2 + (L - n2) * k for k in (.18, .38, .58, .78, 1)]
    ws = []
    for x in xs:
        rr, zc = geom.fus_radius(d, x)
        ws.append(cq.Wire.makeCircle((rr + extra) * FT, V3(x * FT, 0, zc * FT), V3(1, 0, 0)))
    return loft(ws, False)

def ellipsoid(x, z, a, b, c):
    m = cq.Matrix([[a * FT, 0, 0, x * FT], [0, b * FT, 0, 0], [0, 0, c * FT, z * FT]])
    return cq.Workplane(obj=cq.Solid.makeSphere(1.0, V3(0, 0, 0), V3(0, 0, 1), -90, 90, 360).transformGeometry(m))

def build():
    H, xh, _, V, xv, _ = geom.tails(d, g["wing_x_le"] + w.x_ac); zw = -0.70 * R; P = {}
    body = fuselage()
    P["fuselage"] = (body, (.95, .95, .96))
    xc = g["wing_x_le"] + .48 * w.cr
    b = d.get("belly_fairing")
    P["wing_fairing"] = (ellipsoid(b["x_center_ft"], b["z_center_ft"], b["half_length_ft"], b["half_width_ft"], b["half_height_ft"]) if b else ellipsoid(xc, zw - .15, .82 * w.cr, .98 * R, .30 * R + .35), (.90, .90, .92))
    kw = w.ct / 2.837
    for side, n in ((1, "right"), (-1, "left")):
        P[f"wing_{n}"] = (half_surface(w, g["wing_x_le"], zw, d["wing"]["dihedral_deg"], side, .018, twist=(1.5, -1.5)), (.86, .87, .90))
        ext, ye, _ = geom.te_extension(d)
        if ye:                                          # inboard trailing-edge extension, same thickness in ft
            td = math.tan(math.radians(d["wing"]["dihedral_deg"]))
            def st(y, add):
                c = w.chord(y); tc = (w.tc_root + (w.tc_tip - w.tc_root) * y / w.semi) * c / (c + add); a0 = math.radians(1.5 - 3 * y / w.semi)
                return section(c + add, tc, lambda x, z: (g["wing_x_le"] + y * w.tan_le + .25 * c + (x - .25 * c) * math.cos(a0) + z * math.sin(a0), side * y, zw + y * td + z * math.cos(a0) - (x - .25 * c) * math.sin(a0)), .018 * c / (c + add))
            P[f"wing_{n}"] = (cq.Workplane(obj=cq.Compound.makeCompound([loft([st(0, ext), st(ye, 0)]).val(), loft([st(ye, 0), st(w.semi, 0)]).val()])), (.86, .87, .90))
        # winglet: short blended-look tip fin
        yt = w.semi; zt = zw + yt * math.tan(math.radians(d["wing"]["dihedral_deg"])); xt = g["wing_x_le"] + yt * w.tan_le
        def wl(k, h, out, back):
            c = w.ct * k; return section(c, .09, lambda x, z: (xt + back + x + (w.ct - w.ct), side * (yt + out + z * -.94), zt + h + z * .34), 0)
        P[f"winglet_{n}"] = (loft([wl(.98, .03, -.05, .03), wl(.42, 2.5 * kw, .75 * kw, 1.95 * kw)]), (.10, .22, .45))
    zfin = 0.55 * R - .35
    fin = lambda y: section(V.chord(y), V.tc_root, lambda x, z: (xv + y * V.tan_le + x, z, zfin + y), 0)
    P["fin"] = (loft([fin(0), fin(V.semi)]), (.10, .22, .45))
    for side, n in ((1, "right"), (-1, "left")):
        P[f"tailplane_{n}"] = (half_surface(H, xh, zfin + V.semi - .02, -1.5, side, 0), (.86, .87, .90))
    P["tail_bullet"] = (ellipsoid(xh + .5 * H.cr, zfin + V.semi, .62 * H.cr, .26, .27), (.10, .22, .45))
    e = d["engine"]; ln, rn, xe, ye, ze = e["nac_len_ft"], e["nac_dia_ft"] / 2, e["x_front_ft"], e["y_ft"], e["z_ft"]
    for side, n in ((1, "right"), (-1, "left")):
        pr = [(0, .80), (.05, .90), (.22, .99), (.42, 1.0), (.70, .90), (1.0, .64)]
        prof = cq.Workplane("XY").moveTo(0, .80 * rn * FT).spline([(a * ln * FT, b * rn * FT) for a, b in pr[1:]], includeCurrent=True)
        prof = prof.lineTo(ln * FT, .58 * rn * FT).lineTo(.80 * ln * FT, .58 * rn * FT).lineTo(.80 * ln * FT, 0).lineTo(.13 * ln * FT, 0).lineTo(.13 * ln * FT, .70 * rn * FT).close()
        nac = prof.revolve(360, (0, 0, 0), (1, 0, 0)).translate((xe * FT, side * ye * FT, ze * FT))
        P[f"nacelle_{n}"] = (nac, (.80, .81, .84))
        P[f"fan_{n}"] = (cq.Workplane("YZ").circle(.70 * rn * FT).extrude(.05 * FT).translate(((xe + .115 * ln) * FT, side * ye * FT, ze * FT)), (.12, .13, .16))
        ps = lambda y, k: section(ln * k, .09, lambda x, z: (xe + ln * .22 + x, side * y, ze + z), 0)
        P[f"pylon_{n}"] = (loft([ps(R * .55, .66), ps(ye - .80 * rn, .60)]), (.90, .90, .92))
    if "hybrid" in d:                                    # placeholder envelopes for the DMVE pods
        q = d["hybrid"]; y = q["y_ft"]; c = w.chord(y); rp = q["pod_dia_ft"] / 2; xl = g["wing_x_le"] + y * w.tan_le
        zl = zw + y * math.tan(math.radians(d["wing"]["dihedral_deg"])); zp = zl - .06 * c - rp - .30
        for side, n in ((1, "right"), (-1, "left")):
            P[f"dmve_pod_{n}"] = (ellipsoid(xl + .30 * c, zp, q["pod_len_ft"] / 2, rp, rp).translate((0, side * y * FT, 0)), (.55, .20, .62))
            k = lambda z, cc: section(cc, .09, lambda a, b: (xl + .10 * c + a, side * y + b, z), 0)
            P[f"dmve_pylon_{n}"] = (loft([k(zp + .3 * rp, .50 * c), k(zl, .60 * c)]), (.86, .87, .90))
    # glazing: thin caps cut from a slightly larger body
    skin = fuselage(.035).cut(fuselage(-.03, x0=.2, x1=L - .1))
    glass = None
    big = f["cabin_ft"] > 30; count = 10 if big else 6
    for i in range(count):
        x = (f["nose_ft"] + (4.6 + i * 5.1 if big else 3.0 + i * 2.55)) * FT; wp = cq.Workplane("XZ").center(x, (.95 if big else .62) * FT)
        c = (wp.sketch().rect(2.1 * FT, 1.35 * FT).vertices().fillet(.38 * FT).finalize() if big else wp.ellipse(.42 * FT, .58 * FT)).extrude(2 * R * FT, both=True)
        glass = c if glass is None else glass.add(c)
    P["cabin_windows"] = (cq.Workplane(obj=cq.Compound.makeCompound([skin.intersect(cq.Workplane(obj=s)).val() for s in glass.solids().vals()])), (.06, .08, .12))
    kx, kz = f["nose_ft"] / 11, R / 2.875
    pane = cq.Workplane("XZ").polyline([(q[0] * kx * FT, q[1] * kz * FT) for q in ((4.3, 2.1), (5.9, 1.05), (8.7, .95), (8.25, 2.0), (6.9, 2.55), (6.5, 4), (4.3, 4))]).close().extrude(2 * R * FT, both=True)
    post = cq.Workplane("XY").box(12 * kx * FT, .12 * FT, 9 * kz * FT).translate((6 * kx * FT, 0, 0))
    P["windshield"] = (skin.intersect(pane).cut(post), (.06, .08, .12))
    return P

def landing_gear():
    """Extended gear, static height: legs, axles, tires. Doors and braces are not modelled."""
    o = json.load(open(f"{ROOT}/design/{NAME}_gear.json")); q = d["gear"]; zg = q["ground_z_ft"]; G = {}; grey, black = (.62, .64, .67), (.08, .08, .09)
    cyl = lambda p, v, r, h: cq.Solid.makeCylinder(r * FT, h * FT, V3(*[a * FT for a in p]), V3(*v))
    def leg(name, x, y, D, B, gap, top, r):
        D, B = D / 12, B / 12; za = zg + D / 2; h = (gap + B) / 2
        G[name + "_leg"] = (cq.Workplane(obj=cyl((x, y, za), (0, 0, 1), r, top - za)), grey)
        G[name + "_axle"] = (cq.Workplane(obj=cyl((x, y - h, za), (0, 1, 0), r * .6, 2 * h)), grey)
        for k, s in (("a", -1), ("b", 1)):
            t = cq.Workplane(obj=cyl((x, y + s * h - B / 2, za), (0, 1, 0), D / 2, B)).edges().fillet(B * .28 * FT); G[f"{name}_tire_{k}"] = (t, black)
            G[f"{name}_hub_{k}"] = (cq.Workplane(obj=cyl((x, y + s * h - B * .54, za), (0, 1, 0), D * .27, B * 1.08)), grey)
    for s, n in ((1, "main_right"), (-1, "main_left")): leg(n, o["main_x_ft"], s * q["pivot_y_ft"], *o["main_tire_in"], q["wheel_gap_ft"], o["leg_pivot_z_ft"] + .3, .30)
    leg("nose", o["nose_x_ft"], 0, *o["nose_tire_in"], .3, -2.2, .20); return G

def mesh(shape, tol=4.0):
    import vtk
    vs, ts = shape.tessellate(tol, .12); p = vtk.vtkPoints(); c = vtk.vtkCellArray()
    for v in vs: p.InsertNextPoint(v.x, v.y, v.z)
    for t in ts:
        c.InsertNextCell(3)
        for i in t: c.InsertCellPoint(i)
    m = vtk.vtkPolyData(); m.SetPoints(p); m.SetPolys(c)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(m); n.SetFeatureAngle(35); n.SplittingOn(); n.ConsistencyOn(); n.AutoOrientNormalsOn(); n.Update(); return n.GetOutput()

def render(parts, views):
    import vtk
    ren = vtk.vtkRenderer(); win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.AddRenderer(ren)
    for s, col in parts.values():
        for v in s.vals():
            mp = vtk.vtkPolyDataMapper(); mp.SetInputData(mesh(v)); mp.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(mp)
            q = a.GetProperty(); q.SetColor(*col); q.SetInterpolationToPhong(); q.SetAmbient(.28); q.SetDiffuse(.72); q.SetSpecular(.25); q.SetSpecularPower(30); ren.AddActor(a)
    cx, cz = L / 2 * FT, 2 * FT
    for name, (dirn, up, scale, size, bg) in views.items():
        cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); ren.SetBackground(*bg[0]); ren.SetBackground2(*bg[1]); ren.SetGradientBackground(True)
        n = math.sqrt(sum(q * q for q in dirn)); cam.SetFocalPoint(cx, 0, cz); cam.SetPosition(*(c + 40000 * q / n for c, q in zip((cx, 0, cz), dirn))); cam.SetViewUp(*up)
        cam.SetParallelScale(scale * L / 50 * FT); win.SetSize(*size); ren.ResetCameraClippingRange()
        ren.RemoveAllLights(); k = vtk.vtkLightKit(); k.AddLightsToRenderer(ren); win.Render()
        im = vtk.vtkWindowToImageFilter(); im.SetInput(win); im.ReadFrontBufferOff(); im.Update()
        wr = vtk.vtkPNGWriter(); wr.SetFileName(f"{ROOT}/docs/img/{name}.png"); wr.SetInputData(im.GetOutput()); wr.Write()

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/cad/out", exist_ok=True); os.makedirs(f"{ROOT}/docs/img", exist_ok=True)
    P = build(); asm = cq.Assembly(name=d["name"])
    for k, (s, c) in P.items():
        bad = [v for v in s.vals() if not v.isValid()]; vol = sum(v.Volume() for v in s.vals())
        print(f"{k:18s} valid={not bad} volume={vol/FT**3:9.3f} ft3")
        if bad or vol <= 0: raise SystemExit(f"bad solid: {k}")
        asm.add(s, name=k, color=cq.Color(*c))
    asm.export(f"{ROOT}/cad/out/{NAME}_exterior.step")
    comp = cq.Compound.makeCompound([v for s, _ in P.values() for v in s.vals()]); bb = comp.BoundingBox()
    cq.exporters.export(cq.Workplane(obj=comp), f"{ROOT}/cad/out/{NAME}_exterior.stl", tolerance=6, angularTolerance=.2)
    dims = {"overall_length_ft": bb.xlen / FT, "span_over_winglets_ft": bb.ylen / FT, "airframe_height_no_gear_ft": bb.zlen / FT}
    json.dump(dims, open(f"{ROOT}/cad/out/{"" if NAME == "bpj1" else NAME + "_"}dimensions.json", "w"), indent=1); print(dims)
    W = ((1, 1, 1), (1, 1, 1)); S = ((.86, .90, .95), (.55, .68, .83))
    V = {"hero": ((-1, -.95, .42), (0, 0, 1), 17, (1600, 900), S), "rear": ((1, .9, .55), (0, 0, 1), 15, (1600, 900), S),
               "top": ((0, 0, 1), (-1, 0, 0), 31, (1100, 1100), W), "side": ((0, -1, 0), (0, 0, 1), 11, (1600, 600), W), "front": ((-1, 0, 0), (0, 0, 1), 11, (1600, 600), W)}
    render(P, V if NAME == "bpj1" else {f"{NAME}_{k}": V[k] for k in (("hero", "front") if NAME == "bpj1h" else V)})
    if NAME == "bpj2h":
        G = landing_gear(); ga = cq.Assembly(name="BPJ-2H landing gear")
        for k, (q, c) in G.items():
            if not all(v.isValid() and v.Volume() > 0 for v in q.vals()): raise SystemExit(f"bad solid: {k}")
            ga.add(q, name=k, color=cq.Color(*c))
        ga.export(f"{ROOT}/cad/out/{NAME}_landing_gear.step")
        render({**P, **G}, {f"{NAME}_gear": ((-1, -.85, .10), (0, 0, 1), 16.5, (1600, 900), S), f"{NAME}_gear_front": V["front"], f"{NAME}_gear_side": V["side"]})
