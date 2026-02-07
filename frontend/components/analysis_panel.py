# Analysis Panel Component - Display analysis results

import streamlit as st
from typing import Dict, Any, Optional


def display_architecture_analysis(analysis: Dict) -> None:
    """Display architecture analysis results."""
    st.header("🏛️ Architecture Analysis")
    
    if "analysis" in analysis:
        # Parse and format the analysis
        content = analysis["analysis"]
        
        # Try to split into sections
        if isinstance(content, str):
            # Display as markdown
            st.markdown(content)
        else:
            st.json(content)
    else:
        st.warning("No architecture analysis available")


def display_pattern_summary(patterns: Dict) -> None:
    """Display pattern detection summary."""
    st.header("🎨 Pattern Detection")
    
    if "patterns" in patterns:
        content = patterns["patterns"]
        
        if isinstance(content, str):
            st.markdown(content)
        else:
            st.json(content)
    else:
        st.warning("No patterns detected")


def display_codebase_explanation(explanation: str) -> None:
    """Display the AI-generated codebase explanation."""
    st.header("📖 Codebase Explanation")
    st.markdown("*Like an experienced engineer explaining after weeks of study*")
    
    st.divider()
    
    if explanation:
        st.markdown(explanation)
    else:
        st.warning("No explanation available. Run analysis first.")


def display_summary_metrics(summary: Dict) -> None:
    """Display summary metrics in a nice grid."""
    st.header("📊 Codebase Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📁 Files", summary.get("total_files", 0))
    with col2:
        st.metric("⚡ Functions", summary.get("total_functions", 0))
    with col3:
        st.metric("🔷 Classes", summary.get("total_classes", 0))
    with col4:
        st.metric("📦 Modules", len(summary.get("modules", [])))
    
    # Entry points
    if summary.get("entry_points"):
        st.subheader("🚀 Entry Points")
        for entry in summary["entry_points"]:
            st.markdown(f"• `{entry}`")
    
    # External dependencies
    if summary.get("external_imports"):
        with st.expander("📦 External Dependencies"):
            imports = summary["external_imports"][:20]
            cols = st.columns(4)
            for i, imp in enumerate(imports):
                with cols[i % 4]:
                    st.markdown(f"`{imp}`")


def display_graph_summary(graphs: Dict) -> None:
    """Display summary of all graphs."""
    st.header("🔗 Dependency Graphs")
    
    graph_info = {
        "file_dependency": ("📁", "File Dependencies", "Shows which files import which other files"),
        "module_dependency": ("📦", "Module Dependencies", "Shows package-level dependencies"),
        "call_graph": ("📞", "Call Graph", "Shows function/method call relationships"),
        "class_inheritance": ("🔷", "Class Inheritance", "Shows class hierarchy and inheritance"),
        "semantic_graph": ("🧠", "Semantic Graph", "Shows conceptual relationships")
    }
    
    for graph_type, graph_data in graphs.items():
        icon, title, desc = graph_info.get(graph_type, ("📊", graph_type, ""))
        stats = graph_data.get("stats", {})
        
        with st.expander(f"{icon} {title}"):
            st.caption(desc)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Nodes", stats.get("nodes", 0))
            with col2:
                st.metric("Edges", stats.get("edges", 0))
            with col3:
                dag_status = "✓ Acyclic" if stats.get("is_dag") else "⚠ Has Cycles"
                st.metric("Structure", dag_status)
            
            # Show cycles warning
            cycles = graph_data.get("cycles", [])
            if cycles:
                st.warning(f"⚠️ {len(cycles)} circular dependencies found!")


def display_hotspots(hotspots: list) -> None:
    """Display code hotspots."""
    st.subheader("🔥 Code Hotspots")
    st.caption("Components that are most connected and may need careful attention")
    
    if not hotspots:
        st.info("No significant hotspots detected")
        return
    
    for hotspot in hotspots:
        risk_color = "🔴" if hotspot.get("risk") == "high" else "🟡"
        
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{risk_color} {hotspot['target'].split('::')[-1]}**")
                st.caption(f"Type: {hotspot['type']} | Connections: {hotspot['connections']}")
                st.text(hotspot.get("reason", ""))
            with col2:
                st.metric("Risk", hotspot.get("risk", "unknown").upper())
        st.divider()


def display_fragile_components(fragile: list) -> None:
    """Display fragile components (single points of failure)."""
    st.subheader("⚠️ Fragile Components")
    st.caption("Components that act as bottlenecks in the codebase")
    
    if not fragile:
        st.info("No significant fragile components detected")
        return
    
    for component in fragile:
        risk_color = "🔴" if component.get("risk") == "high" else "🟡"
        
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{risk_color} {component['target'].split('::')[-1]}**")
                st.caption(f"Centrality Score: {component.get('centrality', 0):.3f}")
                st.text(component.get("reason", ""))
            with col2:
                st.metric("Risk", component.get("risk", "unknown").upper())
        st.divider()


def display_loading_state(message: str = "Analyzing...") -> None:
    """Display a loading state."""
    with st.spinner(message):
        st.empty()
