"""Render a VTK proxy preview when Blender is unavailable.

This is a deliberately separate proxy implementation; it is not a Blender render.
It produces stills and a silent H.264 MP4 for fast art-direction review.
"""
from __future__ import annotations
import math
from pathlib import Path
import random
import subprocess
import vtk

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "output"
FRAMES = OUT / "frames"
OUT.mkdir(parents=True, exist_ok=True)
FRAMES.mkdir(parents=True, exist_ok=True)
W, H, FPS, SECONDS = 540, 960, 30, 6
N = FPS * SECONDS
random.seed(1907)

# Approximate palette taken from visual inspection of the supplied reference.
C = {
 "snow": (0.79,0.84,0.86), "snow_hi": (0.91,0.93,0.94), "ice": (0.55,0.65,0.71),
 "ice_edge": (0.29,0.41,0.49), "water": (0.11,0.18,0.24),
 "mountain_dark": (0.40,0.49,0.57), "mountain_mid": (0.53,0.61,0.68),
 "mountain_lit": (0.65,0.72,0.77), "mountain_snow": (0.78,0.84,0.87),
 "wood": (0.38,0.26,0.17), "wood_light": (0.52,0.37,0.24), "wood_dark": (0.15,0.11,0.08),
 "balloon": (0.105,0.112,0.13), "seam": (0.15,0.16,0.18), "ship": (0.035,0.045,0.055), "flag": (0.72,0.55,0.21)
}
ren = vtk.vtkRenderer()
ren.SetBackground(0.055,0.085,0.145)
ren.SetBackground2(0.22,0.30,0.39)
ren.SetGradientBackground(True)

rw = vtk.vtkRenderWindow()
rw.SetOffScreenRendering(1)
rw.SetMultiSamples(0)
rw.SetSize(W,H)
rw.AddRenderer(ren)


def prop(color, rough=0.9):
    p=vtk.vtkProperty(); p.SetColor(*color); p.SetAmbient(0.42); p.SetDiffuse(0.62); p.SetSpecular(0.16); p.SetSpecularPower(28); p.SetInterpolationToFlat(); return p


def add_poly(poly, color=None, scalars=False, name=""):
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputData(poly)
    if scalars: mapper.SetScalarModeToUseCellData(); mapper.SetColorModeToDirectScalars(); mapper.ScalarVisibilityOn()
    else: mapper.ScalarVisibilityOff()
    actor=vtk.vtkActor(); actor.SetMapper(mapper)
    if color is not None: actor.SetProperty(prop(color))
    if scalars: actor.GetProperty().LightingOff()
    if name: actor.SetObjectName(name)
    ren.AddActor(actor); return actor


def cube(center, size, color, name=""):
    s=vtk.vtkCubeSource(); s.SetCenter(*center); s.SetXLength(size[0]); s.SetYLength(size[1]); s.SetZLength(size[2]); s.Update()
    return add_poly(s.GetOutput(), color, name=name)


def sphere(center, radius, color, scale=(1,1,1), theta=18, phi=12, name=""):
    s=vtk.vtkSphereSource(); s.SetCenter(*center); s.SetRadius(radius); s.SetThetaResolution(theta); s.SetPhiResolution(phi); s.SetLatLongTessellation(False); s.Update()
    actor=add_poly(s.GetOutput(),color,name=name); actor.SetScale(*scale); return actor


def tube(points, radius, color, name=""):
    pts=vtk.vtkPoints()
    for p in points: pts.InsertNextPoint(*p)
    lines=vtk.vtkCellArray(); line=vtk.vtkPolyLine(); line.GetPointIds().SetNumberOfIds(len(points))
    for i in range(len(points)): line.GetPointIds().SetId(i,i)
    lines.InsertNextCell(line)
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetLines(lines)
    f=vtk.vtkTubeFilter(); f.SetInputData(pd); f.SetRadius(radius); f.SetNumberOfSides(6); f.CappingOn(); f.Update()
    return add_poly(f.GetOutput(),color,name=name)


def floe(x,y,r,i):
    src=vtk.vtkRegularPolygonSource(); src.SetNumberOfSides(7); src.SetRadius(r); src.SetCenter(x,y,-0.02); src.SetNormal(0,0,1); src.GeneratePolygonOn(); src.Update()
    ex=vtk.vtkLinearExtrusionFilter(); ex.SetInputConnection(src.GetOutputPort()); ex.SetExtrusionTypeToVectorExtrusion(); ex.SetVector(0,0,0.13); ex.CappingOn(); ex.Update()
    add_poly(ex.GetOutput(), C["ice_edge"], name=f"floe edge {i}")
    top=vtk.vtkRegularPolygonSource(); top.SetNumberOfSides(7); top.SetRadius(r*0.91); top.SetCenter(x,y,0.13); top.SetNormal(0,0,1); top.GeneratePolygonOn(); top.Update()
    add_poly(top.GetOutput(), C["snow_hi"], name=f"floe top {i}")


def mountain(x,y,w,h,d,index):
    # Seven vertices and large triangular facets; cell colors create a low-poly ridge.
    v=[(-w/2,-d/2,0),(w/2,-d/2,0),(0,-d/2,h),(-w/2,d/2,0),(w/2,d/2,0),(0,d/2,h*.88),(0,0,h*.55)]
    faces=[(0,1,6),(1,4,6),(4,5,6),(5,3,6),(3,0,6),(0,2,6),(2,1,6)]
    pts=vtk.vtkPoints()
    for a,b,c in v: pts.InsertNextPoint(a+x,b+y,c)
    polys=vtk.vtkCellArray()
    cols=vtk.vtkUnsignedCharArray(); cols.SetNumberOfComponents(3); cols.SetName("facet-color")
    opts=[C["mountain_dark"],C["mountain_mid"],C["mountain_lit"],C["mountain_snow"]]
    for j,f in enumerate(faces):
        tri=vtk.vtkTriangle()
        for k,idx in enumerate(f): tri.GetPointIds().SetId(k,idx)
        polys.InsertNextCell(tri)
        clr=random.choice([opts[0],opts[1],opts[1],opts[2],opts[3]])
        cols.InsertNextTypedTuple(tuple(int(vv*255) for vv in clr))
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(polys); pd.GetCellData().SetScalars(cols)
    return add_poly(pd,scalars=True,name=f"mountain {index}")

# Broad ground and water planes.
cube((0,-2,-0.34),(42,34,0.55),C["snow"],"snow shelf")
cube((0,12,-0.42),(50,24,0.26),C["water"],"polar water")

# Angular mountains.
for i, spec in enumerate([(-9,10.5,9,5.6,2.5),(-4.7,11,7,4.7,2.2),(0,12.2,9,6.0,2.8),(5.2,11.6,8.8,5.3,2.7),(9.2,10.4,7.5,4.5,2.3)],1):
    mountain(*spec,i)

# Foreground and midground floes.
for i,(x,y,r) in enumerate([(-5.7,-8,1.15),(-3.2,-9.1,1),(0,-8.8,1.25),(3.1,-8,1.05),(5.2,-6.2,.9),(-4.2,-5.5,.75),(1.7,-5.2,.85),(4.4,-10,.85),(-1.7,-11,.8),(7.2,-8.7,.9),(-7,-10.8,.85),(.2,2.8,.8),(4,3.7,.7),(-4.5,3.4,.65)],1):
    floe(x,y,r,i)

# Timber frame and vertical planks.
cube((0,0,1.85),(3.75,2.25,3.55),C["wood"],"timber core")
wood_palette=[C["wood_light"],C["wood"],(0.43,0.29,0.19)]
for i,x in enumerate([-1.55,-1.10,-.65,-.20,.25,.70,1.15,1.60]):
    cube((x,-1.145,1.9),(.40,.10,3.30),wood_palette[i%3],f"front plank {i}")
for side in (-1,1):
    for i,y in enumerate([-.85,-.35,.15,.65,.95]):
        cube((side*1.89,y,1.9),(.10,.46,3.3),wood_palette[(i+1)%3],f"side plank {side}-{i}")
for z in (.25,.55,3.48):
    cube((0,-1.25,z),(4,.18,.18),C["wood_dark"],"front rail")
    cube((0,1.25,z),(4,.18,.18),C["wood"],"back rail")
for x in (-1.85,1.85):
    for y in (-1.18,1.18): cube((x,y,1.9),(.22,.22,3.65),C["wood_dark"],"corner post")
cube((0,0,3.75),(4.05,2.55,.22),C["wood_light"],"top deck")

# Dark faceted balloon with restrained seam lines.
sphere((0,0,5.65),1.57,C["balloon"],scale=(1,.96,1.12),theta=20,phi=14,name="charcoal balloon")
for angle in (0,math.pi/2,math.pi,3*math.pi/2):
    pts=[]
    for j in range(25):
        phi=math.radians(12+j*(156/24))
        pts.append((1.58*math.sin(phi)*math.cos(angle),1.51*math.sin(phi)*math.sin(angle),5.65+1.75*math.cos(phi)))
    tube(pts,.012,C["seam"],"balloon seam")
# Collar and suspension ropes.
cube((0,0,4.02),(.58,.58,.32),C["wood_dark"],"balloon collar")
for i,(sx,sy) in enumerate([(-.92,-.72),(.92,-.72),(-.92,.72),(.92,.72)]):
    tube([(sx,sy,3.92),(sx*.9,sy*.9,4.25),(sx*.62,sy*.62,4.62)],.018,C["wood_dark"],f"suspension cable {i}")

# Distant ship silhouette.
cube((2.9,6.2,.27),(1.35,.42,.25),C["ship"],"distant ship hull")
for i,(x,height) in enumerate([(-.32,2.5),(.36,1.9)]):
    cube((2.9+x,6.2,.5+height/2),(.045,.045,height),C["ship"],f"mast {i}")
    # Simple triangular sail.
    pts=vtk.vtkPoints(); pts.InsertNextPoint(2.9+x,6.13,.55); pts.InsertNextPoint(2.9+x+.58,6.13,.62); pts.InsertNextPoint(2.9+x+.02,6.13,.55+height*.78)
    tri=vtk.vtkTriangle(); tri.GetPointIds().SetId(0,0); tri.GetPointIds().SetId(1,1); tri.GetPointIds().SetId(2,2)
    ca=vtk.vtkCellArray(); ca.InsertNextCell(tri); pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca); add_poly(pd,C["ship"],name=f"sail {i}")

# Small warm accent flag.
cube((2.8,-.3,1.0),(.035,.035,2.0),C["wood_dark"],"flag pole")
pts=vtk.vtkPoints(); pts.InsertNextPoint(2.82,-.32,1.8); pts.InsertNextPoint(3.45,-.32,1.65); pts.InsertNextPoint(2.82,-.32,1.48)
tri=vtk.vtkTriangle(); tri.GetPointIds().SetId(0,0); tri.GetPointIds().SetId(1,1); tri.GetPointIds().SetId(2,2)
ca=vtk.vtkCellArray(); ca.InsertNextCell(tri); pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca); add_poly(pd,C["flag"],name="ochre flag")

# Broad cool directional lights.
key=vtk.vtkLight(); key.SetLightTypeToSceneLight(); key.SetPosition(-8,-12,18); key.SetFocalPoint(0,0,2); key.SetIntensity(0.95); key.SetColor(0.84,0.90,1.0); ren.AddLight(key)
fill=vtk.vtkLight(); fill.SetLightTypeToSceneLight(); fill.SetPosition(7,-5,9); fill.SetFocalPoint(0,0,3); fill.SetIntensity(0.28); fill.SetColor(0.64,0.77,0.92); ren.AddLight(fill)

cam=ren.GetActiveCamera(); cam.SetViewAngle(34); cam.SetViewUp(0,0,1); cam.SetClippingRange(.1,300)


def save_png(path):
    rw.Render()
    capture=vtk.vtkWindowToImageFilter(); capture.SetInput(rw); capture.SetInputBufferTypeToRGB(); capture.ReadFrontBufferOff(); capture.Update()
    writer=vtk.vtkPNGWriter(); writer.SetFileName(str(path)); writer.SetInputConnection(capture.GetOutputPort()); writer.Write()

# Save the opening style frame.
cam.SetPosition(5.0,-23.5,8.2); cam.SetFocalPoint(0,.7,3.35)
save_png(OUT/"opening_style_frame.png")

# Render a six-second push-in at 30 fps.
for frame in range(N):
    t=frame/(N-1)
    eased=t*t*(3-2*t)
    pos=(5.0+(2.8-5.0)*eased, -23.5+(-18.9+23.5)*eased, 8.2+(7.2-8.2)*eased)
    foc=(0, .7+(.3-.7)*eased, 3.35+(3.55-3.35)*eased)
    cam.SetPosition(*pos); cam.SetFocalPoint(*foc)
    cam.SetViewUp(0,0,1)
    save_png(FRAMES/f"frame_{frame+1:04d}.png")
    if frame in (N//2, N-1):
        save_png(OUT/("midpoint_style_frame.png" if frame==N//2 else "closing_style_frame.png"))

mp4=OUT/"tubba_style_test_proxy.mp4"
cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate",str(FPS),"-i",str(FRAMES/"frame_%04d.png"),"-an","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",str(mp4)]
subprocess.run(cmd,check=True)
print(f"Proxy frames: {N} @ {FPS} fps, {W}x{H}")
print(f"Silent proxy video: {mp4}")
