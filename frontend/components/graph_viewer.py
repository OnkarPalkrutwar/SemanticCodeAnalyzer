# Graph Viewer Component - Interactive graph visualizations

import streamlit as st
import plotly.graph_objects as go
import networkx as nx
from pyvis.network import Network
import tempfile
import os
from typing import Dict, Any, Optional


def create_plotly_graph(graph_data: Dict, title: str = "Graph") -> go.Figure:
    """Create an interactive Plotly graph from graph data."""
    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])
    
    if not nodes:
        return None
    
    # Create NetworkX graph for layout
    G = nx.DiGraph()
    for node in nodes:
        G.add_node(node["id"])
    for edge in edges:
        G.add_edge(edge["source"], edge["target"])
    
    # Calculate positions
    try:
        if len(G.nodes()) < 50:
            pos = nx.spring_layout(G, k=2, iterations=50)
        else:
            pos = nx.kamada_kawai_layout(G)
    except:
        pos = nx.random_layout(G)
    
    # Create edge traces
    edge_x = []
    edge_y = []
    for edge in edges:
        if edge["source"] in pos and edge["target"] in pos:
            x0, y0 = pos[edge["source"]]
            x1, y1 = pos[edge["target"]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    # Create node traces
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    
    # Color mapping by type
    color_map = {
        "file": "#4CAF50",
        "module": "#2196F3",
        "function": "#FF9800",
        "method": "#FF5722",
        "class": "#9C27B0",
        "entity": "#00BCD4",
        "action": "#FFC107",
        "external_class": "#607D8B"
    }
    
    for node in nodes:
        node_id = node["id"]
        if node_id in pos:
            x, y = pos[node_id]
            node_x.append(x)
            node_y.append(y)
            node_text.append(node.get("label", node_id))
            node_type = node.get("type", "file")
            node_color.append(color_map.get(node_type, "#9E9E9E"))
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        text=node_text,
        textposition="top center",
        textfont=dict(size=10),
        marker=dict(
            showscale=False,
            color=node_color,
            size=15,
            line=dict(width=2, color='white')
        )
    )
    
    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            title=dict(text=title, font=dict(size=16)),
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
    )
    
    return fig


def create_pyvis_graph(graph_data: Dict, title: str = "Graph", height: str = "600px") -> str:
    """Create an interactive PyVis graph and return HTML path."""
    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])
    
    if not nodes:
        return None
    
    # Create PyVis network
    net = Network(height=height, width="100%", directed=True, bgcolor="#1a1a2e", font_color="white")
    
    # Color mapping
    color_map = {
        "file": "#4CAF50",
        "module": "#2196F3",
        "function": "#FF9800",
        "method": "#FF5722",
        "class": "#9C27B0",
        "entity": "#00BCD4",
        "action": "#FFC107",
        "external_class": "#607D8B"
    }
    
    # Add nodes
    for node in nodes:
        node_id = node["id"]
        label = node.get("label", node_id.split("::")[-1])
        node_type = node.get("type", "file")
        color = color_map.get(node_type, "#9E9E9E")
        
        # Create tooltip
        tooltip = f"<b>{label}</b><br>Type: {node_type}"
        if "file" in node:
            tooltip += f"<br>File: {node['file']}"
        if "docstring" in node and node["docstring"]:
            tooltip += f"<br>{node['docstring'][:100]}..."
        
        net.add_node(node_id, label=label[:20], color=color, title=tooltip, size=20)
    
    # Add edges
    for edge in edges:
        edge_type = edge.get("type", "depends")
        color = "#888888"
        if edge_type == "inherits":
            color = "#9C27B0"
        elif edge_type == "calls":
            color = "#FF9800"
        elif edge_type == "imports":
            color = "#4CAF50"
        
        net.add_edge(edge["source"], edge["target"], color=color, title=edge_type)
    
    # Physics settings
    net.set_options("""
    var options = {
      "nodes": {
        "font": {"size": 12}
      },
      "edges": {
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.5}},
        "smooth": {"type": "cubicBezier"}
      },
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -50,
          "centralGravity": 0.005,
          "springLength": 100
        },
        "minVelocity": 0.75,
        "solver": "forceAtlas2Based"
      }
    }
    """)
    
    # Save to temp file
    temp_dir = tempfile.gettempdir()
    html_path = os.path.join(temp_dir, f"graph_{title.replace(' ', '_')}.html")
    net.save_graph(html_path)
    
    return html_path


def display_graph_selector(graph_types: list) -> str:
    """Display graph type selector."""
    graph_labels = {
        "file_dependency": "📁 File Dependencies",
        "module_dependency": "📦 Module Dependencies",
        "call_graph": "📞 Call Graph",
        "class_inheritance": "🔷 Class Inheritance",
        "semantic_graph": "🧠 Semantic Graph"
    }
    
    options = [graph_labels.get(gt, gt) for gt in graph_types]
    selection = st.selectbox("Select Graph Type", options)
    
    # Map back to key
    for key, label in graph_labels.items():
        if label == selection:
            return key
    return graph_types[0] if graph_types else None


def display_graph_stats(stats: Dict) -> None:
    """Display graph statistics."""
    cols = st.columns(4)
    
    with cols[0]:
        st.metric("Nodes", stats.get("nodes", 0))
    with cols[1]:
        st.metric("Edges", stats.get("edges", 0))
    with cols[2]:
        st.metric("Density", f"{stats.get('density', 0):.3f}")
    with cols[3]:
        st.metric("Is DAG", "✓" if stats.get("is_dag", False) else "✗")
    
    # Most connected
    if "most_dependencies" in stats and stats["most_dependencies"]:
        st.write("**Most Dependencies:**")
        for node, count in stats["most_dependencies"][:3]:
            st.write(f"  • `{node.split('::')[-1]}`: {count}")


def render_graph_component(analyzer, graph_type: str) -> None:
    """Render a graph with controls."""
    if not analyzer.graph_builder or graph_type not in analyzer.graph_builder.graphs:
        st.warning("No graph data available. Run analysis first.")
        return
    
    # Get graph data
    graph_data = analyzer.get_graph_data(graph_type)
    stats = analyzer.graph_builder.get_graph_stats(graph_type)
    
    # Display stats
    display_graph_stats(stats)
    
    # Visualization options
    viz_type = st.radio("Visualization", ["Interactive (PyVis)", "Plotly"], horizontal=True)
    
    if viz_type == "Interactive (PyVis)":
        html_path = create_pyvis_graph(graph_data, graph_type)
        if html_path:
            with open(html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            st.components.v1.html(html_content, height=600)
    else:
        fig = create_plotly_graph(graph_data, graph_type.replace("_", " ").title())
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Show cycles if any
    cycles = analyzer.graph_builder.find_cycles(graph_type)
    if cycles:
        with st.expander(f"⚠️ Circular Dependencies ({len(cycles)} found)"):
            for i, cycle in enumerate(cycles[:5]):
                st.write(f"**Cycle {i+1}:** {' → '.join([c.split('::')[-1] for c in cycle])}")
