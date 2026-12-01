import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="OncoFOXP-Sense | Modelo 3D", page_icon="🧬", layout="wide")

st.markdown("""
<style>
.stApp{background:#071521;color:#eaf4f7}
[data-testid="stSidebar"]{background:#102635}
.block-container{max-width:1800px;padding-top:1.2rem}
h1,h2,h3{color:#eaf7fa}
.component{background:linear-gradient(145deg,#102b3b,#0b1e2b);
border:1px solid #285064;border-radius:13px;padding:13px;
min-height:115px;margin-bottom:12px}
.num{display:inline-block;background:#1b6972;color:white;
border-radius:8px;padding:3px 9px;font-weight:800}
.ctitle{color:#70ded5;font-weight:750;margin-top:7px}
.cdesc{color:#dcecf2;font-size:.88rem;margin-top:5px}
</style>
""", unsafe_allow_html=True)

def box(x,y,z,dx,dy,dz,color,name,opacity=1):
    v=[(x,y,z),(x+dx,y,z),(x+dx,y+dy,z),(x,y+dy,z),
       (x,y,z+dz),(x+dx,y,z+dz),(x+dx,y+dy,z+dz),(x,y+dy,z+dz)]
    f=[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),
       (1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)]
    return go.Mesh3d(x=[p[0] for p in v],y=[p[1] for p in v],z=[p[2] for p in v],
        i=[a[0] for a in f],j=[a[1] for a in f],k=[a[2] for a in f],
        color=color,opacity=opacity,name=name,flatshading=True,
        hovertemplate=name+"<extra></extra>",
        lighting=dict(ambient=.65,diffuse=.8,specular=.25,roughness=.7))

def line(points,color,width,name):
    p=np.asarray(points)
    return go.Scatter3d(x=p[:,0],y=p[:,1],z=p[:,2],mode="lines",
        line=dict(color=color,width=width),name=name,
        hovertemplate=name+"<extra></extra>")

def ball(center,r,color,name):
    u=np.linspace(0,2*np.pi,22); v=np.linspace(0,np.pi,14)
    x=center[0]+r*np.outer(np.cos(u),np.sin(v))
    y=center[1]+r*np.outer(np.sin(u),np.sin(v))
    z=center[2]+r*np.outer(np.ones_like(u),np.cos(v))
    return go.Surface(x=x,y=y,z=z,colorscale=[[0,color],[1,color]],
        showscale=False,opacity=1,name=name,
        hovertemplate=name+"<extra></extra>",
        lighting=dict(ambient=.7,diffuse=.8,specular=.3))

def build_device(internal=True,markers=True,stage=0):
    f=go.Figure()
    add=lambda *a,**k:f.add_trace(box(*a,**k))
    # Carcasa y cubierta
    add(0,0,0,12,5.2,.75,"#263b4b","Carcasa principal")
    add(.35,.35,.75,11.3,4.5,.22,"#536d7d","Cubierta superior",.95)
    # Cartucho y canal microfluídico
    add(.8,2,1.02,7,1.45,.62,"#70c8d2","Cartucho microfluídico",.28)
    f.add_trace(line([(1,2.72,1.36),(2.2,2.72,1.36),(3.5,2.72,1.36),
        (5,2.72,1.36),(6.3,2.72,1.36),(7.55,2.72,1.36)],
        "#54d8dc",15,"Canal microfluídico"))
    # Entrada de muestra
    add(.55,2.25,1.1,.45,.9,1.5,"#8f2437","Puerto de entrada de muestra")
    add(.48,2.2,2.58,.6,1,.18,"#d34b55","Tapa de entrada")
    # Separación de plasma
    add(2.3,2.18,1.18,1.35,1.08,.35,"#d6a64c","Cámara de separación de plasma",.8)
    # Biosensor y sondas
    add(4.25,2.18,1.18,1.45,1.08,.28,"#247eaa","Biosensor de ctDNA")
    if internal:
        for x in np.linspace(4.42,5.48,6):
            f.add_trace(line([(x,2.35,1.48),(x,2.72,1.72)],
                "#f2c65f",5,"Sonda de reconocimiento"))
    # Módulo de dispensación
    add(6.2,2.18,1.18,1.35,1.08,.35,"#7955a8","Módulo de dispensación",.85)
    f.add_trace(line([(6.45,2.72,1.65),(7,2.72,1.65),(7.7,2.72,1.65)],
        "#b58be8",10,"Canal de dispensación"))
    # Depósito de ASO
    add(8.15,3,1,1.05,1.05,1.8,"#6541a0","Depósito de nanopartículas con ASO",.65)
    add(8.05,2.9,2.82,1.25,1.25,.18,"#b2bfc9","Tapa del depósito")
    # Microbomba
    add(7.55,2,1.05,.65,1.35,.95,"#b9c6ce","Microbomba")
    f.add_trace(ball((7.88,2.68,1.55),.23,"#44d5d0","Rotor de microbomba"))
    # Electrónica
    add(3.1,.28,.95,3.1,.95,.12,"#102f28","Compartimento electrónico")
    add(3.35,.48,1.09,2.55,.55,.08,"#16845e","Placa electrónica")
    add(4.25,.65,1.19,.55,.25,.12,"#21c9d2","Microcontrolador")
    # Pantalla
    add(9.65,.55,.85,2,2.25,.35,"#d4dde3","Módulo de pantalla")
    add(9.82,.72,1.22,1.66,1.86,.08,"#061b2c","Pantalla")
    sx=np.linspace(10,11.25,50); sy=1.62+.18*np.sin(np.linspace(0,3*np.pi,50))
    f.add_trace(go.Scatter3d(x=sx,y=sy,z=np.full_like(sx,1.34),mode="lines",
        line=dict(color="#32e0d2",width=7),name="Lectura en pantalla"))
    f.add_trace(ball((10.65,.48,1.15),.17,"#17cde0","Botón de encendido"))
    # Elementos que cambian con la etapa seleccionada
    if internal and stage in (0,1):
        for i in range(8):
            f.add_trace(ball((1.25+i*.38,2.72,1.52),.09,"#e75f6c","Componente sanguíneo ilustrativo"))
    elif internal and stage in (2,3,4):
        for i in range(6):
            f.add_trace(ball((4.45+i*.18,2.68,1.78),.07,"#f1c65d","Elemento molecular ilustrativo"))
    elif internal and stage in (5,6):
        for i in range(7):
            f.add_trace(ball((6.45+i*.15,2.72,1.78),.08,"#bd8bea","Partícula ilustrativa"))
    # Marcadores discretos: los nombres completos están en las tarjetas inferiores.
    if markers:
        pts=[(.78,3.65,3.05,"1","Entrada de muestra"),
             (2.95,4.15,2.85,"2","Separación de plasma"),
             (4.95,4.15,2.65,"3","Biosensor de ctDNA"),
             (6.75,4.2,2.95,"4","Módulo de dispensación"),
             (8.72,4.45,3.45,"5","Depósito de ASO"),
             (7.85,1.45,2.95,"6","Microbomba"),
             (4.65,.15,2.15,"7","Electrónica")]
        for x,y,z,n,label in pts:
            f.add_trace(go.Scatter3d(x=[x],y=[y],z=[z],mode="markers+text",
                text=[n],textposition="top center",
                textfont=dict(size=14,color="white"),
                marker=dict(size=7,color="#42dfd0",line=dict(color="white",width=1)),
                showlegend=False,name=f"{n}. {label}",
                hovertemplate=f"{n}. {label}<extra></extra>"))
    f.update_layout(height=900,autosize=True,margin=dict(l=0,r=0,t=12,b=0),
        paper_bgcolor="#071521",plot_bgcolor="#071521",showlegend=False,
        scene=dict(bgcolor="#071521",
            xaxis=dict(visible=False,range=[-.8,12.8]),
            yaxis=dict(visible=False,range=[-.8,5.9]),
            zaxis=dict(visible=False,range=[-.2,4.4]),
            aspectmode="data",
            camera=dict(eye=dict(x=1.45,y=1.55,z=1.05),
                        center=dict(x=0,y=0,z=0),
                        projection=dict(type="perspective")),
            dragmode="orbit"))
    return f

# Encabezado
st.markdown("""
<div style="display:flex;align-items:center;gap:16px;margin-bottom:8px">
 <div style="font-size:48px">🧬</div>
 <div><h1 style="margin:0;font-size:2.8rem">OncoFOXP-Sense</h1>
 <div style="color:#9edce2;font-size:1.15rem">Modelo 3D interactivo del dispositivo</div></div>
</div>
<div style="border-left:3px solid #42dfd0;padding-left:12px;color:#a8c5d1">
Vista esquemática del dispositivo ensamblado. Gira el modelo, acerca la vista
y consulta los nombres en la guía numerada.
</div>
""",unsafe_allow_html=True)

stages=["Ingreso de muestra","Separación de plasma","Reconocimiento del ctDNA",
"Transducción electroquímica","Procesamiento electrónico",
"Mecanismo molecular anti-FOXP3","Dispensación demostrativa"]

with st.sidebar:
    st.header("Controles del modelo")
    internal=st.checkbox("Mostrar componentes internos",True)
    labels=st.checkbox("Mostrar marcadores numerados",True)
    stage=st.selectbox("Resaltar etapa del funcionamiento",range(7),
        format_func=lambda i:f"{i+1}. {stages[i]}")
    st.markdown("---")
    st.caption("Arrastra para girar. Usa la rueda del mouse para acercar o alejar. Pasa el cursor sobre los componentes para identificarlos.")

st.markdown("## Vista general del dispositivo")
st.plotly_chart(build_device(internal,labels,stage),width="stretch",
    config={"displaylogo":False,"scrollZoom":True,"responsive":True,
    "toImageButtonOptions":{"format":"png","filename":"OncoFOXP_Sense_modelo_3D",
    "height":1200,"width":1800,"scale":2}})

st.markdown("## Identificación de componentes")
items=[
("1","Entrada de muestra","Puerto que representa el ingreso de la muestra sanguínea."),
("2","Cartucho y separación de plasma","Estructura microfluídica que representa el recorrido y la separación conceptual del plasma."),
("3","Biosensor de ctDNA","Zona de reconocimiento molecular mediante sondas representadas esquemáticamente."),
("4","Módulo de dispensación","Canal conceptual asociado al desplazamiento del fluido de demostración."),
("5","Depósito de ASO","Reservorio conceptual de nanopartículas lipídicas con oligonucleótidos antisentido."),
("6","Microbomba","Componente esquemático que representa el movimiento del fluido."),
("7","Electrónica y microcontrolador","Compartimento que representa la placa electrónica y el procesamiento."),
("8","Pantalla","Interfaz visual donde se representa la lectura ilustrativa.")]
cols=st.columns(4)
for i,(n,title,desc) in enumerate(items):
    with cols[i%4]:
        st.markdown(f'<div class="component"><span class="num">{n}</span>'
        f'<div class="ctitle">{title}</div><div class="cdesc">{desc}</div></div>',
        unsafe_allow_html=True)

st.markdown("## Secuencia funcional representada")
short=["Ingreso","Plasma","ctDNA","Señal","Procesamiento","Anti-FOXP3","Dispensación"]
cols=st.columns(7)
for i,col in enumerate(cols):
    with col:
        bg="#17404b" if i==stage else "#102635"
        border="#42dfd0" if i==stage else "#285064"
        st.markdown(f'<div style="background:{bg};border:1px solid {border};'
        f'border-radius:11px;padding:12px 5px;text-align:center;min-height:82px">'
        f'<div style="font-size:1.3rem;color:#42dfd0;font-weight:850">{i+1}</div>'
        f'<div style="font-size:.78rem;color:#eaf4f7">{short[i]}</div></div>',
        unsafe_allow_html=True)


