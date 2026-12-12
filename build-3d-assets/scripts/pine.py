"""One photographed specimen. Hand contours + polar shell + individual woody scales.
Usage: python -B pine.py Pine_cone2.jpg pine.glb
The original 3457 x 2513 CC0 photograph anchors the UVs and material estimates.
"""
import argparse
from pathlib import Path
import numpy as np
from forms import Model, skin, sweep
from pine_marks import outline, profile, plates
from pine_surface import dry_scales, shelter

PX = 1/20000  # assumed scale only
PI = np.pi
X, T, B = np.array(profile).T
A = np.arange(32)*2*PI/32
U = np.array([3457.,2513.])
DETAIL = [0,1,2,3,4,6,7,8,9,10,12,16]
# The donor list is limited to in-focus portions of the original specimen.


def body(x):
    lo, hi = np.interp(x, X, T), np.interp(x, X, B)
    return (lo+hi)/2, (hi-lo)/2


def round_edge(vertices):
    v = np.array(vertices, float)
    area = np.sum(v[:,0]*np.roll(v[:,1], -1)-v[:,1]*np.roll(v[:,0], -1))
    if area < 0:
        v = v[::-1]
    # Keep manual corners, soften only their immediate neighborhoods.
    ring = np.stack((.86*v+.14*np.roll(v,1,0), .86*v+.14*np.roll(v,-1,0)),1).reshape(-1,2)
    ring = np.vstack((ring, ring[0]))
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring,axis=0), axis=1))]
    return np.stack([np.interp(A/(2*PI)*length[-1], length, col) for col in ring.T], 1)


def build(photo):
    import cv2
    raw = cv2.imdecode(np.fromfile(photo, np.uint8), cv2.IMREAD_GRAYSCALE)
    if raw is None or raw.shape != (2513,3457):
        raise ValueError("This reconstruction is registered to Pine_cone2.jpg (3457 x 2513).")
    # Local luminance residual is used only to modulate microrelief, not as absolute depth.
    gray = raw.astype(np.float32)/255
    detail = cv2.GaussianBlur(gray,(9,9),2.1)-cv2.GaussianBlur(gray,(49,49),9)
    points, faces, colours, uv = [], [], [], []
    def append(rings, tex, colors):
        p, f = skin(rings)
        test = p[f]
        signed = np.einsum("ij,ij->",test[:,0]-p.mean(0), np.cross(test[:,1]-test[:,0],test[:,2]-test[:,0]))
        if signed < 0:
            f = f[:,::-1]
        faces.append(f+sum(map(len,points)))
        points.append(p)
        uv.append(np.vstack((tex.reshape(-1,2),tex[0].mean(0),tex[-1].mean(0)))/U)
        colours.append(np.vstack((colors.reshape(-1,3),colors[0].mean(0),colors[-1].mean(0))))
    for back in [0,1]:
        for i,(px,py,poly) in enumerate(plates):
            rng = np.random.default_rng(1284 + i + 976*back)
            contour = round_edge(poly)
            center = contour.mean(0)
            peak = np.array([px,py])*.88 + center*.12
            scale = np.linalg.norm(contour-center, axis=1).mean()
            a0, rad = body(center[0])
            # A broad shoulder, an angled ridge, a raised scar and a bevel going below the lip.
            h = np.array([.038,.09,.15,.23,.32,.43,.55,.66,.76,.85,.92,.966,.999,1.015,1.01,.966,.84,.69,.49,.28,.13])[:,None]
            depth = np.array([.602,.61,.54,.42,.365,.325,.282,.247,.213,.17,.114,.046,-.036,-.137,-.221,-.29,-.34,-.38,-.4,-.42,-.45])[:,None]
            q = peak + (contour[None]-peak)*h[...,None]
            u, v = q.transpose(2,0,1)
            t = np.linspace(0,1,len(h))[:,None]
            c,r = body(u)
            # At the two tips the body radius changes faster than an individual plate.
            # Give the terminal plates a stable support instead of wrapping a sharp cusp.
            if center[0] > 2470:
                c,r = body(2470 + (u-2470)*.46)
            if center[0] < 570:
                c,r = body(570 + (u-570)*.58)
            # Map measured y positions into the circumference. Use overlapping side margins.
            d = (v-c)/np.maximum(45,r)
            ad = np.abs(d)
            alpha = np.arcsin(np.clip(d,-.82,.82))
            alpha += np.sign(d)*.46*np.tanh(np.maximum(ad-.82,0)*3.95)
            alpha += .017*np.sin(3*A+.4*i)*h
            x = u.copy()
            if center[0] > 2450:
                x -= np.maximum(x-2480,0)*.18
            if center[0] < 570:
                x += np.maximum(560-x,0)*.076
            if back:
                # The hidden hemisphere varies the junctions; retain shared polar borders.
                w = np.cos(alpha)
                x += (34*np.sin(alpha*2+center[0]/300)+rng.uniform(-13,13))*w
                alpha = PI-alpha + (.13*np.cos((u-850)/295)+rng.uniform(-.06,.06))*w
            # UVs on the shoulder follow the photographed scale. Oblique, blurred, and
            # unseen portions use individual focused donors with independent registration.
            direct = not back and i in {0,1,2,3,4,6,7,8,9,10,11,12,13,14,15,16,17,20,23,24,37}
            if direct:
                donor = contour
                crown = peak
                spread = .948
            else:
                j = int(rng.choice(DETAIL))
                sx,sy,vertices=plates[j]
                donor = np.roll(round_edge(vertices),rng.integers(32), axis=0)
                mc = donor.mean(0)
                crown = .7*np.array([sx,sy])+.30*mc
                spread = rng.uniform(.72,.961)
            tex = crown+(donor[None]-crown)*(np.minimum(1,h)*spread)[...,None]
            tx, ty = tex.astype(int).transpose(2,0,1)
            wood = detail[ty,tx]
            ridge = np.cos(A*2+rng.uniform(-PI,PI)) * .096 + .06*np.sin(3*A+i)
            grain = rng.normal(0,.009,(len(h),len(A)))
            shoulder = (.5+.5*np.cos(A*2+i*1.873))**3
            slope = np.clip((h-.15)*2,0,1)*np.clip((1.12-h)*3.2,0,1)
            z = depth*rng.uniform(.83,1.21) + ridge*slope + grain*np.minimum(1,h*5)
            z += wood * .182 * np.clip(h*10,0,1)
            z += .115*np.cos(A+i*2.4)*np.exp(-((h-.285)/.235)**2)
            z -= .081 * shoulder * np.exp(-((h-.205)/.078)**2)
            z += .095*np.cos(A+rng.uniform(0,PI))*np.minimum(h*2,1)
            # Foreshortening near the contour must not stretch scale relief.
            radius = np.maximum(14,r) + scale*z*(1-.38*np.abs(np.sin(alpha)))
            # Inner shafts continue to the axis, tapering and bending into the woody core.
            s = np.array([0]*15+[.065,.20,.395,.60,.805,.939])[:,None]
            target_x = center[0] + min((2620-center[0])*.43,rad*.48)
            xc = (x*(1-s) + target_x*s)
            yc,_ = body(xc)
            ca = np.arcsin(np.clip((center[1]-a0)/rad, -.99,.99))
            if back:
                ca = PI-ca
            alpha = alpha*(1-s)+ca*s
            rho = np.maximum(radius*(1-s) + (.10*rad)*s,4)
            xyz = np.stack((xc-1520, 1180-yc-rho*np.sin(alpha), rho*np.cos(alpha)), -1)
            # Compact planar roots buried inside the heart. Keep the final cap convex.
            base = xyz[-1].mean(0)
            outward = np.array([-.45,-np.sin(ca),np.cos(ca)])
            outward /= np.linalg.norm(outward)
            tang = np.array([0,np.cos(ca),np.sin(ca)])
            along = np.cross(tang,outward)
            if not back:
                tang = -tang
            start = xyz[16,0]-xyz[16].mean(0)
            phi = A + np.arctan2(start@tang,start@along)
            disk = np.outer(np.cos(phi),along)+np.outer(np.sin(phi),tang)
            xyz[-1] = base+disk*scale*.04
            xyz[-2] = .57*xyz[-2]+.43*(xyz[-2].mean(0)+disk*scale*.135)
            # Occlude recesses; retain some albedo variation under a moving key.
            shade = np.interp(t[:,0], [0,.38,.54,.65,1],[1,.99,.9,.42,.14])[:,None]
            tint = np.array([1.,rng.uniform(.83,.94),rng.uniform(.66,.80)])
            if not direct:
                shade *= rng.uniform(.59,.91)
            color = np.broadcast_to(shade[...,None]*tint*.82, xyz.shape)
            append(xyz, tex, color)
    # Fit the hidden strips across the two grazing angles. Each interpolated plate
    # has its own bearing, lip and taper. The coverage is unrelated to camera angle.
    rng = np.random.default_rng(952)
    def inferred(x0, angle, radius, length, width, n, cap=0):
        j = DETAIL[n % len(DETAIL)]
        xp, yp, polygon = plates[j]
        source = np.roll(round_edge(polygon),rng.integers(32), axis=0)
        crown = np.array([xp, yp])*.61+source.mean(0)*.39
        h = np.array([.055,.128,.218,.36,.48,.60,.72,.82,.915,.973,1.,1.005,.979,.92,.797,.609,.344,.18])[:,None]
        drop = np.array([.47,.424,.29,.26,.24,.207,.158,.121,.072,.013,-.064,-.127,-.212,-.32,-.51,-.85,-1.23,-1.65])[:,None]
        txt = crown+(source-crown)[None]*(np.minimum(1,h)*rng.uniform(.8,.975))[...,None]
        u,v = txt.astype(int).transpose(2,0,1)
        e = A + .21*np.sin(2*A+n*.45)
        d = (abs(np.cos(e))**1.53+abs(np.sin(e))**1.53)**(-1/1.53)
        edge = 1+.069*np.sin(3*A+.982*n)+.031*np.sin(5*A+n)
        u0 = np.cos(e)*d*edge
        v0 = np.sin(e)*d*edge
        lam = rng.uniform(-.35,.35)
        a = (u0+.31*v0)*h + (.21-.085*np.cos(n))*(h-1)
        b = (v0+lam*u0)*h + .13*np.sin(1.37*n)*(1-h)
        lift = drop+(.082*np.cos(2*A+n*.92)+.062*np.sin(3*A+n))*h
        lift += .17*detail[v,u] + rng.normal(0,.012,lift.shape)
        tail = np.clip((-drop-.22)/1.44,0,1)
        if not cap:
            x = x0+length*a + .31*radius*tail
            c, rad = body(x)
            bearing = angle+b*width/radius
            rr = (rad-22+length*lift)*(1-.36*tail)
            p = np.stack((x-1520,1180-c-rr*np.sin(bearing),rr*np.cos(bearing)),-1)
        else:
            # Small plates around the scar at the axial ends.
            rr = radius+a*length
            y = rr*np.sin(angle)+b*width*np.cos(angle)
            z = rr*np.cos(angle)-b*width*np.sin(angle)
            c = 1258 if cap>0 else 1155
            x = x0+cap*(length*lift-.29*a*length-110*tail)
            p = np.stack((x-1520,1180-c-y,z),-1)
        shade = np.interp(drop[:,0],[-1.65,-.42,-.07,.04,.47],[.09,.21,.56,.88,1])
        if n == 8 and not cap:
            shade *= .58
        tint = np.array([.94,.80,.637])*rng.uniform(.68,1.04)
        append(p,txt,np.broadcast_to(tint*shade[:,None,None],p.shape))
    k = 0
    for sign in (-1,1):
        # Stagger the polar rows. They meet the visible front and the guessed back.
        for row,cols in enumerate([[510,661,855,1084,1350,1640,1932,2209,2437,2542],
                                   [566,741,949,1199,1470,1775,2072,2322,2493]]):
            for idx,x in enumerate(cols):
                x += rng.uniform(-16,16)+sign*18
                c, r0 = body(x)
                rad = max(139,r0)
                wide = min(179,rad*.66)
                ll = min(173,.195*rad+57)
                angle = sign*PI/2 + (-1 if row else 1)*min(.337,115/rad) + rng.uniform(-.064,.064)
                inferred(x,angle,rad,ll,wide,k)
                k += 1
    # A recessed scale occupies a partial gap underneath the two well-lit shoulders.
    for angle in (.23,PI-.23):
        inferred(903,angle,380,166,108,8)
    for cap, x0, rad, sz in [(1,2576,151,108),(-1,484,88,64)]:
        for j in range(7):
            inferred(x0+rng.uniform(-15,15), j*2*PI/7, rad, sz, sz*.93, k, cap)
            k += 1
        inferred(x0+cap*17,.34,1,sz*1.1,sz*1.06,k,cap)
    for angle in (-.14, PI+.14):
        inferred(2583,angle,182,115,101,k,1)
        k += 1
    for angle in (-.5,-1.06,-1.65,-2.3,-2.9):
        inferred(2531+rng.uniform(-7,8),angle,235,114,106,k,1)
        k += 1
    # Inner cone keeps real gaps dark on rotation. It is not the visible outer form.
    xx = np.linspace(460,2490,54)
    yy,rr = body(xx)
    core = sweep(np.stack((xx-1520,1180-yy,np.zeros_like(xx)),1), rr*.716, sides=32,guide=[0,0,1])
    tex = np.stack([np.broadcast_to(1500+np.linspace(0,130,len(xx))[:,None], core.shape[:2]),
                    np.broadcast_to(1130+60*np.sin(A),core.shape[:2])],-1)
    append(core,tex,np.ones_like(core)*[.042,.029,.019])
    # Short broken stalk at the base, partly hidden behind the last scales.
    s = np.linspace(0,1,20)
    stalk = sweep(np.column_stack((852+177*s+32*np.sin(2*s), -158-278*s-39*s*s,55-70*s)),
                  95-18*s+18*np.sin(s*8)+9*np.sin(s*28), sides=32, guide=[0,0,1])
    stalk += np.random.default_rng(213).normal(0,3.8,stalk.shape)
    tex = np.stack((1476+133*s[:,None]+67*np.sin(A),1061+105*s[:,None]+55*np.cos(A)),axis=-1)
    append(stalk,tex,np.ones_like(stalk)*[.44,.34,.25])
    model = Model()
    atlas, color, mr, relief = dry_scales(photo, np.vstack(uv))
    vertices, triangles = np.vstack(points)*PX, np.vstack(faces)
    tint = np.vstack(colours)*shelter(vertices, triangles)[:, None]
    model.add("Pine", (vertices, triangles), rough=1., tint=tint,
              uv=atlas, albedo=color, metallic_roughness=mr, normal=relief, normal_scale=.75,
              split_folds=True)
    return model


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Build a pine cone from the annotations for the bundled Pine_cone2.jpg photo")
    cli.add_argument("photo", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.photo).save(args.output)
    print(f"{len(plates)} measured plates, inferred back, {args.output}")
