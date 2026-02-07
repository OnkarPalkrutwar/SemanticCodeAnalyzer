# Code Viewer Component - Display code with evidence highlighting

import streamlit as st
from typing import Dict, List, Optional, Any


def display_code_with_highlight(
    code: str, 
    language: str = "python",
    highlight_lines: Optional[List[int]] = None,
    start_line: int = 1
) -> None:
    """Display code with optional line highlighting."""
    lines = code.split('\n')
    
    if highlight_lines:
        # Create highlighted version
        highlighted_code = []
        for i, line in enumerate(lines):
            line_num = start_line + i
            if line_num in highlight_lines:
                highlighted_code.append(f">>> {line}")  # Mark highlighted lines
            else:
                highlighted_code.append(f"    {line}")
        code = '\n'.join(highlighted_code)
    
    st.code(code, language=language, line_numbers=True)


def display_file_tree(file_tree: Dict, level: int = 0) -> None:
    """Display file tree structure."""
    for name, content in sorted(file_tree.items()):
        indent = "  " * level
        if content == "file":
            st.markdown(f"`{indent}📄 {name}`")
        else:
            st.markdown(f"`{indent}📁 {name}/`")
            display_file_tree(content, level + 1)


def display_function_card(func: Dict, on_click=None) -> None:
    """Display a function as a card."""
    with st.container():
        col1, col2 = st.columns([3, 1])
        
        with col1:
            icon = "🔧" if func.get("is_method") else "⚡"
            st.markdown(f"**{icon} {func['name']}**")
            st.caption(f"📍 {func['file']}:{func.get('line', '?')}")
            
            if func.get("docstring"):
                st.text(func["docstring"][:100] + "..." if len(func.get("docstring", "")) > 100 else func.get("docstring"))
            
            if func.get("args"):
                st.code(f"({', '.join(func['args'])})", language="python")
        
        with col2:
            if on_click:
                if st.button("Analyze", key=f"analyze_{func['name']}_{func['file']}"):
                    on_click(func['file'], func['name'])
        
        st.divider()


def display_class_card(cls: Dict, on_click=None) -> None:
    """Display a class as a card."""
    with st.container():
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"**🔷 {cls['name']}**")
            st.caption(f"📍 {cls['file']}:{cls.get('line', '?')}")
            
            if cls.get("bases"):
                st.markdown(f"*Inherits from:* `{', '.join(cls['bases'])}`")
            
            if cls.get("methods"):
                methods_display = cls["methods"][:5]
                if len(cls["methods"]) > 5:
                    methods_display.append(f"... +{len(cls['methods']) - 5} more")
                st.markdown(f"*Methods:* `{', '.join(methods_display)}`")
            
            if cls.get("docstring"):
                st.text(cls["docstring"][:100] + "..." if len(cls.get("docstring", "")) > 100 else cls.get("docstring"))
        
        with col2:
            if on_click:
                if st.button("Analyze", key=f"analyze_class_{cls['name']}_{cls['file']}"):
                    on_click(cls['file'], cls['name'])
        
        st.divider()


def display_evidence_panel(evidence: List[Dict]) -> None:
    """Display code evidence for an insight."""
    st.subheader("📝 Code Evidence")
    
    for i, item in enumerate(evidence):
        with st.expander(f"Evidence {i+1}: {item.get('description', 'Code reference')}", expanded=i==0):
            if "code" in item:
                st.code(item["code"], language="python")
            if "file" in item:
                st.caption(f"📍 {item['file']}:{item.get('line', '?')}")
            if "explanation" in item:
                st.info(item["explanation"])


def display_analysis_result(result: Dict) -> None:
    """Display an analysis result with formatting."""
    level = result.get("level", "high")
    
    level_colors = {
        "high": "🔴",
        "medium": "🟡",
        "low": "🟢"
    }
    
    level_titles = {
        "high": "High-Level Analysis (Architecture)",
        "medium": "Medium-Level Analysis (Components)",
        "low": "Low-Level Analysis (Implementation)"
    }
    
    st.markdown(f"### {level_colors.get(level, '⚪')} {level_titles.get(level, 'Analysis')}")
    
    if "analysis" in result:
        analysis = result["analysis"]
        # Format the analysis text
        if isinstance(analysis, str):
            # Split into sections if possible
            sections = analysis.split('\n\n')
            for section in sections:
                if section.strip():
                    st.markdown(section)
        else:
            st.json(analysis)
    
    if "module" in result:
        st.caption(f"Module: {result['module']}")
    
    if "function" in result:
        st.caption(f"Function: {result['function']}")


def display_impact_result(result) -> None:
    """Display impact prediction result."""
    risk_colors = {
        "high": "🔴",
        "medium": "🟡",
        "low": "🟢",
        "unknown": "⚪"
    }
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Risk Level", f"{risk_colors.get(result.risk_level, '⚪')} {result.risk_level.upper()}")
    with col2:
        st.metric("Risk Score", f"{result.risk_score:.2f}")
    with col3:
        st.metric("Type", result.target_type)
    
    if result.direct_impacts:
        st.markdown("**🎯 Direct Impacts:**")
        for impact in result.direct_impacts[:5]:
            st.markdown(f"  • `{impact.split('::')[-1]}`")
    
    if result.indirect_impacts:
        st.markdown("**🔗 Indirect Impacts:**")
        for impact in result.indirect_impacts[:5]:
            st.markdown(f"  • `{impact.split('::')[-1]}`")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if result.safe_changes:
            st.success("**✅ Safe Changes:**")
            for change in result.safe_changes:
                st.markdown(f"  • {change}")
    
    with col2:
        if result.dangerous_changes:
            st.error("**⚠️ Dangerous Changes:**")
            for change in result.dangerous_changes:
                st.markdown(f"  • {change}")
    
    if result.test_priority:
        st.info("**🧪 Test Priority:**")
        for item in result.test_priority[:5]:
            st.markdown(f"  • `{item.split('::')[-1]}`")


def display_pattern_card(pattern) -> None:
    """Display a detected pattern."""
    type_icons = {
        "design_pattern": "🎨",
        "anti_pattern": "⚠️",
        "code_smell": "👃"
    }
    
    icon = type_icons.get(pattern.pattern_type, "📌")
    confidence_bar = "█" * int(pattern.confidence * 10) + "░" * (10 - int(pattern.confidence * 10))
    
    with st.container():
        st.markdown(f"### {icon} {pattern.name}")
        st.caption(f"📍 {pattern.location}")
        st.progress(pattern.confidence, text=f"Confidence: {pattern.confidence:.0%}")
        st.markdown(pattern.description)
        
        if pattern.evidence:
            with st.expander("📝 Evidence"):
                for e in pattern.evidence:
                    st.markdown(f"• {e}")
        
        st.divider()
