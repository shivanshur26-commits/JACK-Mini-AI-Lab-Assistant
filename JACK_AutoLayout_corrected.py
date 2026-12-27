import adsk.core, adsk.fusion, traceback, math, random

def run(context):
    app=adsk.core.Application.get(); ui=app.userInterface
    occ=None
    try:
        design=adsk.fusion.Design.cast(app.activeProduct)
        if not design: raise RuntimeError('Open the JACK design first.')
        root=design.rootComponent
        if any(o.component.name=='JACK_AutoLayout' for o in root.occurrences):
            raise RuntimeError('JACK_AutoLayout already exists. Remove that occurrence before rerunning.')
        bodies={b.name:b for b in root.bRepBodies}
        def body(n):
            if n not in bodies: raise RuntimeError('Missing root body: '+n)
            return bodies[n]
        def center(b):
            q=b.boundingBox; a=q.minPoint; c=q.maxPoint
            return adsk.core.Point3D.create((a.x+c.x)/2,(a.y+c.y)/2,(a.z+c.z)/2)
        f,r,l,rr,t,b=[body('JACK_'+n+'_Panel') for n in ['Front','Rear','Left','Right','Top','Bottom']]
        def axis(a,b):
            v=center(a).vectorTo(center(b)); v.normalize(); return v
        X,Y,Z=axis(l,rr),axis(b,t),axis(f,r)
        if max(abs(X.dotProduct(Y)),abs(X.dotProduct(Z)),abs(Y.dotProduct(Z)))>0.001: raise RuntimeError('Panel axes are not orthogonal.')
        origin=center(f)
        def local(p):
            v=origin.vectorTo(p); return tuple(v.dotProduct(a)*10 for a in (X,Y,Z))
        def bounds(obj):
            q=obj.boundingBox; a=q.minPoint; c=q.maxPoint
            pts=[local(adsk.core.Point3D.create(x,y,z)) for x in (a.x,c.x) for y in (a.y,c.y) for z in (a.z,c.z)]
            return tuple((min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3))
        fb,rb,lb,rrb,tb,bb=map(bounds,(f,r,l,rr,t,b))
        xmin,xmax=lb[0][1],rrb[0][0]; ymin,ymax=bb[1][1],tb[1][0]; zmin,zmax=fb[2][1],rb[2][0]
        dims=(xmax-xmin,ymax-ymin,zmax-zmin)
        if max(abs(a-b) for a,b in zip(dims,(214,134,54)))>1: raise RuntimeError('Unexpected interior dimensions: '+str(dims))
        for n in ('JACK_Touchscreen','JACK_Raspberry_Pi_4','JACK_Battery'): body(n)
        def point(x,y,z):
            p=origin.copy()
            for a,d in zip((X,Y,Z),(x,y,z)):
                v=a.copy(); v.scaleBy(d/10); p.translateBy(v)
            return p
        # Plan in local millimetres before modifying the design.
        def rel(obj):
            return tuple((v[0]-o,v[1]-o) for v,o in zip(bounds(obj),(xmin,ymin,zmin)))
        def rect(pos,size): return tuple((p,p+d) for p,d in zip(pos,size))
        def conflict(a,b,gap=2):
            return all(a[i][0]<b[i][1]+gap-1e-6 and b[i][0]<a[i][1]+gap-1e-6 for i in range(3))
        def inside(a): return all(a[i][0]>=-1e-6 and a[i][1]<=dims[i]+1e-6 for i in range(3))
        battery=body('JACK_Battery'); old=rel(battery)
        bs=tuple(v[1]-v[0] for v in old); bp=tuple(v[0] for v in old)
        pi=rel(body('JACK_Raspberry_Pi_4'))
        carrier=tuple(pi[i] if i!=2 else (pi[2][1]+5,pi[2][1]+8) for i in range(3))
        fixed=[rel(body('JACK_Touchscreen')),pi,carrier,
               rect((162,15,dims[2]-5),(40,40,5)),
               rect((179,94,15),(35,30,30)),rect((169,8,20),(45,20,20))]
        # Other existing root hardware is treated as occupied space too.
        known={'JACK_'+n+'_Panel' for n in ['Front','Rear','Left','Right','Top','Bottom']}
        known.update(['JACK_Touchscreen','JACK_Raspberry_Pi_4','JACK_Battery'])
        fixed.extend(rel(obj) for name,obj in bodies.items() if name not in known)
        specs=[('battery',bs,bp),('buck',(65,40,20),(78,8,15)),
               ('ina',(35,35,15),(78,88,15)),('amp',(30,30,12),(145,8,15)),
               ('fuse',(22,20,15),(116,88,15))]
        candidates={}
        for name,size,pref in specs:
            axes=[]
            for i in range(3):
                hi=dims[i]-size[i]-2
                vals=set(float(v) for v in range(2,int(hi)+1,5))
                vals.update([2,hi,pref[i]])
                axes.append(sorted(v for v in vals if 2<=v<=hi))
            pool=[]
            for x in axes[0]:
                for y in axes[1]:
                    for z in axes[2]:
                        p=(x,y,z); rct=rect(p,size)
                        if inside(rct) and not any(conflict(rct,f) for f in fixed):
                            score=sum((p[i]-pref[i])**2 for i in range(3))
                            pool.append((score,p,rct))
            pool.sort(key=lambda v:v[0]); candidates[name]=pool
            if not pool: raise RuntimeError('No clearance-safe location for '+name+'; no changes made.')
        rng=random.Random(42); plan=None
        for attempt in range(300):
            placed={}; occupied=[]
            order=list(specs)
            if attempt: rng.shuffle(order)
            for name,size,pref in order:
                options=[]
                for item in candidates[name]:
                    if not any(conflict(item[2],o) for o in occupied):
                        options.append(item)
                        if len(options)>= (1 if attempt==0 else 30): break
                if not options: break
                chosen=options[0] if attempt==0 else rng.choice(options)
                placed[name]=chosen[1]; occupied.append(chosen[2])
            if len(placed)==len(specs): plan=placed; break
        if plan is None: raise RuntimeError('No layout found with 2 mm clearance; no changes made. A larger enclosure or revised envelopes may be needed.')
        # Translate the existing battery without changing its dimensions or orientation.
        delta=tuple(plan['battery'][i]-bp[i] for i in range(3))
        if max(map(abs,delta))>1e-6:
            vec=adsk.core.Vector3D.create(0,0,0)
            for ax,d in zip((X,Y,Z),delta):
                v=ax.copy(); v.scaleBy(d/10); vec.add(v)
            mat=adsk.core.Matrix3D.create(); mat.translation=vec
            objs=adsk.core.ObjectCollection.create(); objs.add(battery)
            moves=root.features.moveFeatures
            mi=moves.createInput2(objs); mi.defineAsFreeMove(mat); moves.add(mi)
        occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); comp=occ.component; comp.name='JACK_AutoLayout'
        mgr=adsk.fusion.TemporaryBRepManager.get()
        bf=None
        if design.designType==adsk.fusion.DesignTypes.ParametricDesignType:
            bf=comp.features.baseFeatures.add(); bf.startEdit()
        created=[]
        def add(name,temp):
            obj=comp.bRepBodies.add(temp,bf) if bf else comp.bRepBodies.add(temp)
            if not obj: raise RuntimeError('Could not create '+name)
            obj.name=name; created.append(name); return obj
        def box(name,x,y,z,w,h,d):
            ob=adsk.core.OrientedBoundingBox3D.create(point(x+w/2,y+h/2,z+d/2),X,Y,w/10,h/10,d/10)
            return add(name,mgr.createBox(ob))
        # All coordinates are mm from the inside lower-left corner, viewed from rear.
        def reserve(name,x,y,z,w,h,d): return box(name,xmin+x,ymin+y,zmin+z,w,h,d)
        # Speaker position estimated from the rear grille; verify against actual grille.
        sx=xmin+182; sy=ymin+35
        add('Speaker_40x5_VERIFY_GRILLE',mgr.createCylinderOrCone(point(sx,sy,zmax-5),2,point(sx,sy,zmax),2))
        reserve('Buck_CLEARANCE_65x40x20',*plan['buck'],65,40,20)
        reserve('INA219_CLEARANCE_35x35x15',*plan['ina'],35,35,15)
        reserve('PAM8403_CLEARANCE_30x30x12',*plan['amp'],30,30,12)
        reserve('Switch_CLEARANCE_VERIFY',179,94,15,35,30,30)
        reserve('Charge_CLEARANCE_VERIFY',169,8,20,45,20,20)
        reserve('Inline_fuse_RESERVED_SPACE',*plan['fuse'],22,20,15)
        # Independent Pi support concept, not a cut-ready bracket.
        pb=bounds(body('JACK_Raspberry_Pi_4'))
        # Existing Pi remains unchanged; carrier is an envelope only, placed behind its existing model.
        box('Pi_carrier_CONCEPT_NOT_CUT',pb[0][0],pb[1][0],pb[2][1]+5,pb[0][1]-pb[0][0],pb[1][1]-pb[1][0],3)
        # Camera housing envelope above enclosure, not an actual pivot or fabricated shell.
        box('Camera_housing_ENVELOPE',-20,tb[1][1]+5,(zmin+zmax)/2-11,40,35,22)
        if bf: bf.finishEdit()
        # Existing models and generated envelopes are intentionally separate; do not export these as cuts.
        r.isLightBulbOn=True
        app.activeViewport.fit()
        ui.messageBox('Created '+str(len(created))+' preliminary bodies in JACK_AutoLayout.\nOriginal panels and sketch unchanged; battery translated.\nInterior (mm): '+str(tuple(round(v,2) for v in dims))+'\nRun Inspect > Interference with all component envelopes and panels visible. Movable envelopes planned with 2 mm nominal clearance. Fixed envelopes still require verification.\nDo not laser cut from these envelopes. Carrier, fasteners, port alignment and camera pivot remain unverified.')
    except:
        ui.messageBox('JACK layout stopped. If changes were made, undo them or reopen the saved backup before retrying.\n'+traceback.format_exc())
