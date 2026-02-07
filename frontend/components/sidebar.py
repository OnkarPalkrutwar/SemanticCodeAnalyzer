# Sidebar Component - Navigation and repository selection

import streamlit as st
from typing import List, Callable, Optional


def render_sidebar(
    downloaded_repos: List[str],
    on_github_submit: Callable,
    on_repo_select: Callable,
    on_analyze: Callable,
    current_repo: Optional[str] = None
) -> None:
    """Render the sidebar with navigation and repository controls."""
    
    with st.sidebar:
        # Header
        st.markdown("""
        # 🔬 Semantic Code Analyzer
        *Understand codebases like an experienced engineer*
        """)
        
        st.divider()
        
        # GitHub URL input
        st.subheader("📥 Load Repository")
        
        github_url = st.text_input(
            "GitHub URL",
            placeholder="https://github.com/owner/repo.git",
            help="Enter a GitHub repository URL to download and analyze"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📥 Download", use_container_width=True, type="primary"):
                if github_url:
                    on_github_submit(github_url)
                else:
                    st.warning("Please enter a GitHub URL")
        
        with col2:
            force_download = st.checkbox("Force", help="Re-download even if exists")
        
        st.divider()
        
        # Downloaded repositories
        st.subheader("📁 Repositories")
        
        if downloaded_repos:
            selected_repo = st.selectbox(
                "Select Repository",
                options=downloaded_repos,
                index=downloaded_repos.index(current_repo) if current_repo in downloaded_repos else 0
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📂 Load", use_container_width=True):
                    on_repo_select(selected_repo)
            with col2:
                if st.button("🔍 Analyze", use_container_width=True, type="primary"):
                    on_analyze()
        else:
            st.info("No repositories downloaded yet")
        
        st.divider()
        
        # Navigation
        st.subheader("🧭 Navigation")
        
        pages = {
            "dashboard": "🏠 Dashboard",
            "architecture": "🏛️ Architecture",
            "dependencies": "🔗 Dependencies",
            "patterns": "🎨 Patterns",
            "impact": "⚡ Impact Analysis",
            "explorer": "📂 Code Explorer"
        }
        
        for key, label in pages.items():
            if st.button(label, use_container_width=True, key=f"nav_{key}"):
                st.session_state.current_page = key
        
        st.divider()
        
        # Status
        st.subheader("📊 Status")
        
        if current_repo:
            st.success(f"Loaded: {current_repo}")
        else:
            st.warning("No repository loaded")
        
        # Analysis status
        if st.session_state.get("analysis_complete"):
            st.success("✅ Analysis complete")
        elif st.session_state.get("analyzing"):
            st.info("🔄 Analyzing...")
        
        st.divider()
        
        # Info
        st.caption("""
        **Model:** nvidia/nemotron-3-nano-30b-a3b:free
        **Via:** OpenRouter API
        """)


def render_mini_sidebar_stats(stats: dict) -> None:
    """Render quick stats in sidebar."""
    with st.sidebar:
        st.divider()
        st.subheader("📈 Quick Stats")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Files", stats.get("total_files", 0))
            st.metric("Classes", stats.get("total_classes", 0))
        with col2:
            st.metric("Functions", stats.get("total_functions", 0))
            st.metric("Modules", len(stats.get("modules", [])))
