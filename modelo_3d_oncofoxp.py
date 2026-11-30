import numpy as np
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="OncoFOXP-Sense | Modelo 3D",
    page_icon="🧬",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background:#071521;color:#eaf4f7}
[data-testid="stSidebar"] {background:#102635}
.block-container {max-width:1550px;padding-top:1.1rem}
h1,h2,h3 {color:#eaf7fa}
p,li,label {color:#dcecf2}
div[data-testid="stMetric"] {
    background:#102635;border:1px solid #285064;
    padding:12px;border-radius:12px
}
</style>
""", unsafe_allow_html=True)

# ------------------------ GEOMETRIA 3D ------------------------

def cuboid_mesh(x, y, z, dx, dy, dz, color, opacity=1.0,
                name=None, showlegend=False):
    """Crea un prisma rectangular mediante Mesh3d."""
    vertices = [
        (x, y, z), (x+dx, y, z), (x+dx, y+dy, z), (x, y+dy, z),
        (x, y, z+dz), (x+dx, y, z+dz),
        (x+dx, y+dy, z+dz), (x, y+dy, z+dz)
    ]
    faces = [
        (0,1,2),(0,2,3), (4,6,5),(4,7,6),
        (0,4,5),(0,5,1), (1,5,6),(1,6,2),
        (2,6,7),(2,7,3), (3,7,4),(3,4,0)
    ]
    return go.Mesh3d(
        x=[v[0] for v in vertices],
        y=[v[1] for v in vertices],
        z=[v[2] for v in vertices],
        i=[f[0] for f in faces],
        j=[f[1] for f in faces],
        k=[f[2] for f in faces],
        color=color, opacity=opacity,
        name=name or "Componente",
        showlegend=showlegend,
        flatshading=True,
        hovertemplate=(name or "Componente") + "<extra></extra>"
    )

def tube_trace(points, color, width=8, name=None, opacity=1):
    arr = np.array(points)
    return go.Scatter3d(
        x=arr[:,0], y=arr[:,1], z=arr[:,2],
        mode="lines",
        line=dict(color=color, width=width),
        opacity=opacity,
        name=name or "Canal",
        hovertemplate=(name or "Canal") + "<extra></extra>"
    )

def sphere_trace(center, radius, color, name, opacity=1):
    u = np.linspace(0, 2*np.pi, 18)
    v = np.linspace(0, np.pi, 12)
    x = center[0] + radius*np.outer(np.cos(u), np.sin(v))
    y = center[1] + radius*np.outer(np.sin(u), np.sin(v))
    z = center[2] + radius*np.outer(np.ones_like(u), np.cos(v))
    return go.Surface(
        x=x, y=y, z=z, surfacecolor=np.zeros_like(x),
        colorscale=[[0,color],[1,color]], showscale=False,
        opacity=opacity, name=name,
        hovertemplate=name + "<extra></extra>"
    )

def label_trace(x, y, z, text, color="#f1fbff", size=11):
    return go.Scatter3d(
        x=[x], y=[y], z=[z],
        mode="text",
        text=[text],
        textfont=dict(size=size, color=color),
        showlegend=False,
        hoverinfo="skip"
    )

# ------------------------ ARMADO DEL DISPOSITIVO ------------------------

def build_device(show_internal=True, show_labels=True, flow_stage=0):
    fig = go.Figure()

    # Base principal
    fig.add_trace(cuboid_mesh(
        0, 0, 0, 12, 5.2, 0.75,
        "#263b4b", 1, "Carcasa principal"
    ))

    # Plataforma superior
    fig.add_trace(cuboid_mesh(
        0.35, 0.35, 0.75, 11.3, 4.5, 0.22,
        "#536d7d", 0.95, "Cubierta superior"
    ))

    # Cartucho microfluídico transparente
    fig.add_trace(cuboid_mesh(
        0.8, 2.0, 1.02, 7.0, 1.45, 0.62,
        "#70c8d2", 0.28, "Cartucho microfluídico"
    ))

    # Canal principal por tramos
    channel_points = [
        (1.0,2.72,1.36), (2.2,2.72,1.36),
        (3.5,2.72,1.36), (5.0,2.72,1.36),
        (6.3,2.72,1.36), (7.55,2.72,1.36)
    ]
    fig.add_trace(tube_trace(channel_points, "#54d8dc", 13,
                             "Canal microfluídico"))

    # Entrada de sangre: cuerpo y tapón
    fig.add_trace(cuboid_mesh(
        0.55, 2.25, 1.1, 0.45, 0.9, 1.5,
        "#8f2437", 1, "Puerto de entrada de muestra"
    ))
    fig.add_trace(cuboid_mesh(
        0.48, 2.2, 2.58, 0.6, 1.0, 0.18,
        "#d34b55", 1, "Tapa de entrada"
    ))

    # Cámara de separación
    fig.add_trace(cuboid_mesh(
        2.3, 2.18, 1.18, 1.35, 1.08, 0.35,
        "#d6a64c", 0.8, "Cámara de separación de plasma"
    ))

    # Zona biosensor
    fig.add_trace(cuboid_mesh(
        4.25, 2.18, 1.18, 1.45, 1.08, 0.28,
        "#247eaa", 0.95, "Biosensor de ctDNA"
    ))
    if show_internal:
        # Electrodos y sondas esquemáticas
        for xx in np.linspace(4.42, 5.48, 6):
            fig.add_trace(tube_trace(
                [(xx,2.35,1.48),(xx,2.72,1.72)],
                "#f2c65f", 5, "Sonda de reconocimiento"
            ))

    # Módulo de dispensación y canal
    fig.add_trace(cuboid_mesh(
        6.2, 2.18, 1.18, 1.35, 1.08, 0.35,
        "#7955a8", 0.85, "Módulo de dispensación"
    ))
    fig.add_trace(tube_trace(
        [(6.45,2.72,1.65),(7.0,2.72,1.65),(7.7,2.72,1.65)],
        "#b58be8", 9, "Canal de dispensación"
    ))

    # Depósito de ASO
    fig.add_trace(cuboid_mesh(
        8.15, 3.0, 1.0, 1.05, 1.05, 1.8,
        "#6541a0", 0.65, "Depósito de nanopartículas con ASO"
    ))
    fig.add_trace(cuboid_mesh(
        8.05, 2.9, 2.82, 1.25, 1.25, 0.18,
        "#b2bfc9", 1, "Tapa del depósito"
    ))

    # Microbomba
    fig.add_trace(cuboid_mesh(
        7.55, 2.0, 1.05, 0.65, 1.35, 0.95,
        "#b9c6ce", 1, "Microbomba"
    ))
    fig.add_trace(sphere_trace(
        (7.88,2.68,1.55), 0.23, "#44d5d0", "Rotor de microbomba"
    ))

    # Compartimento electrónico visible en el frontal
    fig.add_trace(cuboid_mesh(
        3.1, 0.28, 0.95, 3.1, 0.95, 0.12,
        "#102f28", 1, "Compartimento electrónico"
    ))
    fig.add_trace(cuboid_mesh(
        3.35, 0.48, 1.09, 2.55, 0.55, 0.08,
        "#16845e", 1, "Placa electrónica"
    ))
    fig.add_trace(cuboid_mesh(
        4.25, 0.65, 1.19, 0.55, 0.25, 0.12,
        "#21c9d2", 1, "Microcontrolador"
    ))

    # Pantalla y soporte frontal derecho
    fig.add_trace(cuboid_mesh(
        9.65, 0.55, 0.85, 2.0, 2.25, 0.35,
        "#d4dde3", 1, "Módulo de pantalla"
    ))
    fig.add_trace(cuboid_mesh(
        9.82, 0.72, 1.22, 1.66, 1.86, 0.08,
        "#061b2c", 1, "Pantalla"
    ))

    # Gráfica dibujada sobre la pantalla
    screen_x = np.linspace(10.0, 11.25, 50)
    screen_y = 1.62 + 0.18*np.sin(np.linspace(0, 3*np.pi, 50))
    screen_z = np.full_like(screen_x, 1.34)
    fig.add_trace(go.Scatter3d(
        x=screen_x, y=screen_y, z=screen_z,
        mode="lines", line=dict(color="#32e0d2", width=6),
        name="Lectura en pantalla"
    ))

    # Botón de encendido
    fig.add_trace(sphere_trace(
        (10.65,0.48,1.15), 0.17, "#17cde0", "Botón de encendido"
    ))

    # Puntos que representan elementos en proceso, según etapa
    if show_internal:
        if flow_stage in (0, 1):
            for i in range(8):
                fig.add_trace(sphere_trace(
                    (1.25 + i*0.38, 2.72, 1.52),
                    0.09, "#e75f6c", "Componente sanguíneo"
                ))
        elif flow_stage in (2, 3, 4):
            for i in range(6):
                fig.add_trace(sphere_trace(
                    (4.45+i*0.18, 2.68, 1.78),
                    0.07, "#f1c65d", "Elemento molecular ilustrativo"
                ))
        elif flow_stage in (5, 6):
            for i in range(7):
                fig.add_trace(sphere_trace(
                    (6.45+i*0.15, 2.72, 1.78),
                    0.08, "#bd8bea", "Partícula ilustrativa"
                ))

    if show_labels:
        labels = [
            (0.65,3.4,2.95,"ENTRADA DE MUESTRA"),
            (2.85,3.8,2.45,"SEPARACIÓN DE PLASMA"),
            (4.95,3.75,2.35,"BIOSENSOR ctDNA"),
            (6.8,3.8,2.45,"MÓDULO ASO"),
            (8.7,4.2,3.2,"DEPÓSITO"),
            (7.85,1.65,2.5,"MICROBOMBA"),
            (4.6,0.3,1.65,"ELECTRÓNICA"),
            (10.65,0.2,3.0,"PANTALLA")
        ]
        for x,y,z,text in labels:
            fig.add_trace(label_trace(x,y,z,text))

    fig.update_layout(
        title=dict(
            text="OncoFOXP-Sense | Modelo 3D esquemático ensamblado",
            font=dict(color="#eaf7fa", size=22)
        ),
        height=720,
        margin=dict(l=0,r=0,t=55,b=0),
        paper_bgcolor="#071521",
        scene=dict(
            bgcolor="#071521",
            xaxis=dict(visible=False, range=[-0.5,12.2]),
            yaxis=dict(visible=False, range=[-0.3,5.8]),
            zaxis=dict(visible=False, range=[0,4.1]),
            aspectmode="manual",
            aspectratio=dict(x=2.1,y=1.0,z=0.7),
            camera=dict(eye=dict(x=1.65,y=1.65,z=1.15))
        ),
        legend=dict(
            orientation="h", yanchor="bottom", y=0.01,
            xanchor="left", x=0.01,
            font=dict(color="#eaf4f7"),
            bgcolor="rgba(7,21,33,.65)"
        )
    )
    return fig

# ------------------------ INTERFAZ ------------------------

st.markdown("""
<div style="display:flex;align-items:center;gap:14px">
    <div style="font-size:44px">🧬</div>
    <div>
        <h1 style="margin:0">OncoFOXP-Sense</h1>
        <div style="color:#9edce2;font-size:1.1rem">
            Modelo 3D interactivo del dispositivo
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Controles del modelo")
    show_internal = st.checkbox("Mostrar componentes internos", True)
    show_labels = st.checkbox("Mostrar nombres de componentes", True)
    stage_names = [
        "Ingreso de muestra",
        "Separación de plasma",
        "Reconocimiento del ctDNA",
        "Transducción electroquímica",
        "Procesamiento electrónico",
        "Mecanismo molecular anti-FOXP3",
        "Dispensación demostrativa"
    ]
    stage = st.selectbox(
        "Resaltar etapa del funcionamiento",
        range(7),
        format_func=lambda i: f"{i+1}. {stage_names[i]}"
    )
    st.markdown("---")
    st.caption("Puedes girar el modelo con el mouse, acercar y alejar con la rueda y cambiar la perspectiva.")

st.markdown("### Vista general del dispositivo")
st.plotly_chart(
    build_device(show_internal, show_labels, stage),
    use_container_width=True,
    config={
        "displaylogo": False,
        "scrollZoom": True,
        "toImageButtonOptions": {
            "format": "png",
            "filename": "OncoFOXP_Sense_modelo_3D",
            "height": 900,
            "width": 1600,
            "scale": 2
        }
    }
)

st.markdown("### Componentes principales")
component_columns = st.columns(4)
components = [
    ("1. Entrada de muestra", "Recibe la muestra representada de sangre."),
    ("2. Cartucho microfluídico", "Representa el recorrido y la separación del plasma."),
    ("3. Biosensor de ctDNA", "Representa las sondas de reconocimiento molecular."),
    ("4. Módulo electrónico", "Representa el potenciostato y el procesamiento."),
    ("5. Pantalla", "Muestra la lectura ilustrativa del sistema."),
    ("6. Depósito de ASO", "Representa el reservorio conceptual de nanopartículas."),
    ("7. Microbomba", "Representa el desplazamiento del fluido."),
    ("8. Módulo de dispensación", "Representa el canal de salida del fluido.")
]
for i, (title, description) in enumerate(components):
    with component_columns[i % 4]:
        st.markdown(
            f"""
            <div style="background:#102635;border:1px solid #285064;
                        border-radius:12px;padding:13px;margin-bottom:12px;min-height:115px">
                <div style="font-weight:700;color:#70ded5">{title}</div>
                <div style="font-size:.9rem;margin-top:7px">{description}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("### Secuencia funcional representada")
flow = st.columns(7)
short_steps = [
    "Ingreso", "Plasma", "ctDNA", "Señal",
    "Procesamiento", "Anti-FOXP3", "Dispensación"
]
for i, col in enumerate(flow):
    with col:
        st.markdown(
            f"""
            <div style="background:#102635;border:1px solid #285064;
                        border-radius:10px;padding:10px 5px;text-align:center;
                        min-height:78px">
                <div style="font-size:1.25rem;color:#42dfd0;font-weight:800">{i+1}</div>
                <div style="font-size:.78rem">{short_steps[i]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.caption(
    "Modelo conceptual de visualización. La geometría, las conexiones y los componentes "
    "son esquemáticos; no constituyen un plano de fabricación ni un dispositivo médico funcional."
)
