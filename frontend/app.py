# Main Streamlit Application - Semantic Code Analyzer

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.analyzer import CodeAnalyzer
from backend.pattern_detector import PatternDetector
from backend.impact_predictor import ImpactPredictor
from backend.chat_service import ChatService
from frontend.components.graph_viewer import (
    display_graph_selector, 
    render_graph_component,
    create_pyvis_graph,
    display_graph_stats
)
from frontend.components.code_viewer import (
    display_function_card,
    display_class_card,
    display_file_tree,
    display_code_with_highlight,
    display_impact_result,
    display_pattern_card,
    display_analysis_result
)
from frontend.components.analysis_panel import (
    display_architecture_analysis,
    display_codebase_explanation,
    display_summary_metrics,
    display_graph_summary,
    display_hotspots,
    display_fragile_components,
    display_pattern_summary
)


# Page configuration
st.set_page_config(
    page_title="Semantic Code Analyzer",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    .stMetric {
        background: rgba(255,255,255,0.05);
        padding: 15px;
        border-radius: 10px;
    }
    .stExpander {
        background: rgba(255,255,255,0.05);
        border-radius: 10px;
    }
    .css-1d391kg {
        background: rgba(26, 26, 46, 0.9);
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if "analyzer" not in st.session_state:
        st.session_state.analyzer = CodeAnalyzer()
    if "current_repo" not in st.session_state:
        st.session_state.current_repo = None
    if "current_page" not in st.session_state:
        st.session_state.current_page = "dashboard"
    if "analysis_complete" not in st.session_state:
        st.session_state.analysis_complete = False
    if "analyzing" not in st.session_state:
        st.session_state.analyzing = False
    if "analysis_results" not in st.session_state:
        st.session_state.analysis_results = {}
    if "chat_service" not in st.session_state:
        st.session_state.chat_service = None
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []


def render_sidebar():
    """Render the sidebar."""
    with st.sidebar:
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
            help="Enter a GitHub repository URL"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            download_btn = st.button("📥 Download", use_container_width=True, type="primary")
        with col2:
            force = st.checkbox("Force", help="Re-download")
        
        if download_btn and github_url:
            with st.spinner("Downloading repository..."):
                try:
                    path = st.session_state.analyzer.load_from_github(github_url, force)
                    st.session_state.current_repo = path.name
                    # Reset state
                    st.session_state.analysis_complete = False
                    st.session_state.analysis_results = {}
                    st.session_state.chat_messages = []
                    st.session_state.chat_service = None
                    
                    st.success(f"Downloaded: {path.name}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        
        st.divider()
        
        # Downloaded repos
        st.subheader("📁 Repositories")
        repos = st.session_state.analyzer.list_downloaded_repos()
        
        if repos:
            selected = st.selectbox("Select Repository", repos)
            
            # Warning if selected != current
            if st.session_state.current_repo and selected != st.session_state.current_repo:
                st.warning(f"⚠️ Switch to {selected}?")
                
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📂 Load", use_container_width=True):
                    from config import REPOS_DIR
                    repo_path = REPOS_DIR / selected
                    st.session_state.analyzer.load_from_path(repo_path)
                    st.session_state.current_repo = selected
                    # Reset state
                    st.session_state.analysis_complete = False
                    st.session_state.analysis_results = {}
                    st.session_state.chat_messages = []
                    st.session_state.chat_service = None
                    
                    st.rerun()
            
            with col2:
                if st.button("🔍 Analyze", use_container_width=True, type="primary"):
                    st.session_state.analyzing = True
                    st.rerun()
        else:
            st.info("No repositories downloaded")
        
        st.divider()
        
        # Navigation
        st.subheader("🧭 Navigation")
        
        pages = {
            "dashboard": "🏠 Dashboard",
            "chat": "💬 Chat with Code",
            "architecture": "🏛️ Architecture",
            "dependencies": "🔗 Dependencies",
            "patterns": "🎨 Patterns",
            "impact": "⚡ Impact Analysis",
            "explorer": "📂 Code Explorer"
        }
        
        for key, label in pages.items():
            if st.button(label, use_container_width=True, key=f"nav_{key}"):
                st.session_state.current_page = key
                st.rerun()
        
        st.divider()
        
        # Status
        if st.session_state.current_repo:
            st.success(f"📦 {st.session_state.current_repo}")
            
            if st.session_state.analysis_complete:
                st.success("✅ Analysis complete")
            
            # Quick stats
            if st.session_state.analyzer.summary:
                summary = st.session_state.analyzer.summary
                st.metric("Files", summary.get("total_files", 0))
                st.metric("Functions", summary.get("total_functions", 0))
        else:
            st.warning("No repository loaded")


def render_dashboard():
    """Render the dashboard page."""
    st.header("🏠 Dashboard")
    
    if not st.session_state.current_repo:
        st.info("👈 Enter a GitHub URL in the sidebar to get started")
        
        st.markdown("""
        ### Welcome to Semantic Code Analyzer!
        
        This tool helps you understand large, complex codebases by:
        
        - 🏛️ **Discovering Architecture** - Understand the hidden structure
        - 🔗 **Mapping Dependencies** - See how components connect
        - 🎨 **Detecting Patterns** - Find design patterns and anti-patterns
        - ⚡ **Predicting Impact** - Know what breaks when you change code
        - 📖 **Explaining Like an Expert** - Get insights backed by evidence
        
        ### Quick Start
        
        1. Enter a GitHub URL (e.g., `https://github.com/owner/repo.git`)
        2. Click **Download** to fetch the repository
        3. Click **Analyze** to run the full analysis
        4. Explore the results using the navigation menu
        """)
        return
    
    # Show summary if available
    if st.session_state.analyzer.summary:
        display_summary_metrics(st.session_state.analyzer.summary)
        
        # File tree
        with st.expander("📁 File Structure"):
            file_tree = st.session_state.analyzer.summary.get("file_tree", {})
            display_file_tree(file_tree)
    
    # Show analysis results if available
    if st.session_state.analysis_complete and st.session_state.analysis_results:
        results = st.session_state.analysis_results
        
        st.divider()
        
        # Graph summary
        if "graphs" in results:
            display_graph_summary(results["graphs"])
        
        # Codebase explanation
        if "analysis" in results and "explanation" in results["analysis"]:
            st.divider()
            display_codebase_explanation(results["analysis"]["explanation"])


def render_architecture():
    """Render the architecture page."""
    st.header("🏛️ Architecture Analysis")
    
    if not st.session_state.analysis_complete:
        st.warning("Run analysis first to see architecture insights")
        return
    
    results = st.session_state.analysis_results
    
    if "analysis" in results:
        if "architecture" in results["analysis"]:
            display_architecture_analysis(results["analysis"]["architecture"])


def render_dependencies():
    """Render the dependencies page."""
    st.header("🔗 Dependency Analysis")
    
    if not st.session_state.analysis_complete:
        st.warning("Run analysis first to see dependency graphs")
        return
    
    analyzer = st.session_state.analyzer
    
    # Graph selector
    graph_types = list(analyzer.graph_builder.graphs.keys())
    selected_graph = display_graph_selector(graph_types)
    
    st.divider()
    
    # Render the selected graph
    render_graph_component(analyzer, selected_graph)


def render_patterns():
    """Render the patterns page."""
    st.header("🎨 Pattern Detection")
    
    if not st.session_state.analysis_complete:
        st.warning("Run analysis first to see detected patterns")
        return
    
    results = st.session_state.analysis_results
    
    # AI pattern analysis
    if "analysis" in results and "patterns" in results["analysis"]:
        display_pattern_summary(results["analysis"]["patterns"])
    
    st.divider()
    
    # Run pattern detector
    if st.session_state.analyzer.parser:
        detector = PatternDetector(st.session_state.analyzer.parser)
        patterns = detector.detect_all()
        
        if patterns:
            tabs = st.tabs(["Design Patterns", "Anti-Patterns", "Code Smells"])
            
            with tabs[0]:
                design = [p for p in patterns if p.pattern_type == "design_pattern"]
                if design:
                    for p in design:
                        display_pattern_card(p)
                else:
                    st.info("No design patterns detected")
            
            with tabs[1]:
                anti = [p for p in patterns if p.pattern_type == "anti_pattern"]
                if anti:
                    for p in anti:
                        display_pattern_card(p)
                else:
                    st.info("No anti-patterns detected")
            
            with tabs[2]:
                smells = [p for p in patterns if p.pattern_type == "code_smell"]
                if smells:
                    for p in smells:
                        display_pattern_card(p)
                else:
                    st.info("No code smells detected")


def render_impact():
    """Render the impact analysis page."""
    st.header("⚡ Impact Analysis")
    
    if not st.session_state.analysis_complete:
        st.warning("Run analysis first to use impact analysis")
        return
    
    analyzer = st.session_state.analyzer
    
    # Create impact predictor
    predictor = ImpactPredictor(analyzer.graph_builder, analyzer.parser)
    
    # Hotspots
    col1, col2 = st.columns(2)
    
    with col1:
        hotspots = predictor.find_hotspots()
        display_hotspots(hotspots)
    
    with col2:
        fragile = predictor.find_fragile_components()
        display_fragile_components(fragile)
    
    st.divider()
    
    # Select component to analyze
    st.subheader("🎯 Analyze Specific Component")
    
    col1, col2 = st.columns(2)
    
    with col1:
        files = analyzer.get_file_list()
        file_options = [f["path"] for f in files]
        selected_file = st.selectbox("Select File", file_options)
    
    with col2:
        if selected_file:
            file_info = analyzer.parser.files.get(selected_file)
            if file_info:
                functions = [f.name for f in file_info.functions]
                classes = [c.name for c in file_info.classes]
                all_components = functions + classes
                selected_component = st.selectbox("Select Component", all_components or ["(no components)"])
    
    if st.button("🔍 Analyze Impact", type="primary"):
        if selected_file and selected_component:
            with st.spinner("Analyzing impact..."):
                # Determine if function or class
                file_info = analyzer.parser.files.get(selected_file)
                is_function = selected_component in [f.name for f in file_info.functions]
                
                if is_function:
                    result = predictor.predict_function_impact(selected_file, selected_component)
                else:
                    result = predictor.predict_class_impact(selected_file, selected_component)
                
                display_impact_result(result)
                
                # Also get AI analysis
                st.divider()
                st.subheader("🤖 AI Impact Analysis")
                ai_result = analyzer.predict_impact(selected_file, selected_component)
                if "impact_analysis" in ai_result:
                    st.markdown(ai_result["impact_analysis"])


def render_explorer():
    """Render the code explorer page."""
    st.header("📂 Code Explorer")
    
    if not st.session_state.current_repo:
        st.warning("Load a repository first")
        return
    
    analyzer = st.session_state.analyzer
    
    # Tabs for files, functions, classes
    tabs = st.tabs(["📁 Files", "⚡ Functions", "🔷 Classes"])
    
    with tabs[0]:
        files = analyzer.get_file_list()
        for f in files[:50]:
            with st.expander(f"📄 {f['path']}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Size", f"{f['size']} bytes")
                with col2:
                    st.metric("Functions", f['functions'])
                with col3:
                    st.metric("Classes", f['classes'])
                
                # Show code
                content = analyzer.parser.get_file_content(f['path'])
                if content:
                    st.code(content[:2000] + ("..." if len(content) > 2000 else ""), language="python")
                
                # Analyze button
                if st.button("🔍 Analyze Module", key=f"analyze_file_{f['path']}"):
                    with st.spinner("Analyzing..."):
                        result = analyzer.analyze_module(f['path'])
                        display_analysis_result(result)
    
    with tabs[1]:
        functions = analyzer.get_function_list()
        for func in functions[:100]:
            display_function_card(func)
    
    with tabs[2]:
        classes = analyzer.get_class_list()
        for cls in classes[:50]:
            display_class_card(cls)


def render_chat():
    """Render the chat with codebase page."""
    st.header("💬 Chat with Codebase")
    
    if not st.session_state.current_repo:
        st.warning("👈 Load a repository first to start chatting")
        return
    
    # Initialize chat service if needed
    if st.session_state.chat_service is None:
        st.session_state.chat_service = ChatService(
            st.session_state.analyzer.ai_service,
            st.session_state.analyzer
        )
    
    chat_service = st.session_state.chat_service
    
    # Sidebar with suggestions
    with st.sidebar:
        st.subheader("💡 Suggested Questions")
        suggestions = chat_service.get_suggested_questions()
        for i, suggestion in enumerate(suggestions[:8]):
            if st.button(suggestion, key=f"suggest_{i}", use_container_width=True):
                st.session_state.chat_messages.append({"role": "user", "content": suggestion})
                with st.spinner("Thinking..."):
                    response = chat_service.chat(suggestion)
                    st.session_state.chat_messages.append({"role": "assistant", "content": response})
                st.rerun()
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_messages = []
            chat_service.clear_history()
            st.rerun()
    
    # Chat container
    st.markdown(f"**Chatting about:** `{st.session_state.current_repo}`")
    st.divider()
    
    # Display chat messages
    chat_container = st.container()
    
    with chat_container:
        if not st.session_state.chat_messages:
            st.info("👋 Ask me anything about your codebase! Try one of the suggested questions or type your own.")
        
        for i, message in enumerate(st.session_state.chat_messages):
            if message["role"] == "user":
                with st.chat_message("user", avatar="👤"):
                    st.markdown(message["content"])
            else:
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(message["content"])
    
    # Chat input
    st.divider()
    
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Ask about your codebase...",
            placeholder="e.g., What does the main function do?",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        send_btn = st.button("🚀 Send", type="primary", use_container_width=True)
    
    if send_btn and user_input:
        # Add user message
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        
        # Get AI response
        with st.spinner("🤔 Analyzing codebase..."):
            response = chat_service.chat(user_input)
        
        # Add assistant message
        st.session_state.chat_messages.append({"role": "assistant", "content": response})
        
        st.rerun()
    
    # Quick action buttons
    st.divider()
    st.markdown("**Quick Actions:**")
    
    col1, col2, col3, col4 = st.columns(4)
    
    quick_questions = [
        ("🏛️ Architecture", "Explain the architecture of this codebase"),
        ("🔑 Entry Points", "What are the main entry points?"),
        ("⚠️ Issues", "What potential issues or code smells do you see?"),
        ("📖 Summary", "Give me a brief summary of this project")
    ]
    
    for col, (label, question) in zip([col1, col2, col3, col4], quick_questions):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.chat_messages.append({"role": "user", "content": question})
                with st.spinner("Thinking..."):
                    response = chat_service.chat(question)
                    st.session_state.chat_messages.append({"role": "assistant", "content": response})
                st.rerun()


def run_analysis():
    """Run the full analysis."""
    analyzer = st.session_state.analyzer
    
    st.info("🔍 Running analysis... This may take a moment.")
    
    progress = st.progress(0, text="Starting analysis...")
    
    try:
        progress.progress(10, text="Building graphs...")
        
        # Run analysis
        results = analyzer.analyze(include_ai=True)
        
        progress.progress(90, text="Finalizing...")
        
        st.session_state.analysis_results = results
        st.session_state.analysis_complete = True
        st.session_state.analyzing = False
        
        progress.progress(100, text="Complete!")
        st.success("✅ Analysis complete!")
        
    except Exception as e:
        st.error(f"Analysis failed: {e}")
        st.session_state.analyzing = False
        raise e


def main():
    """Main application entry point."""
    initialize_session_state()
    render_sidebar()
    
    # Check if we need to run analysis
    if st.session_state.analyzing:
        run_analysis()
        st.rerun()
    
    # Render current page
    page = st.session_state.current_page
    
    if page == "dashboard":
        render_dashboard()
    elif page == "chat":
        render_chat()
    elif page == "architecture":
        render_architecture()
    elif page == "dependencies":
        render_dependencies()
    elif page == "patterns":
        render_patterns()
    elif page == "impact":
        render_impact()
    elif page == "explorer":
        render_explorer()


if __name__ == "__main__":
    main()
