# Semantic Code Analyzer - Configuration

import os
from pathlib import Path

# ============================================
# API Configuration
# ============================================
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_API_KEY = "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"
MODEL_NAME = "nvidia/nemotron-3-nano-30b-a3b:free"

# ============================================
# Paths - Use absolute paths
# ============================================
BASE_DIR = Path(__file__).parent.resolve()
REPOS_DIR = BASE_DIR / "repos"
TEMP_DIR = BASE_DIR / "temp"
CACHE_DIR = BASE_DIR / "cache"

# Create directories if they don't exist
for directory in [REPOS_DIR, TEMP_DIR, CACHE_DIR]:
    directory.mkdir(exist_ok=True)

# ============================================
# Analysis Settings
# ============================================
SUPPORTED_EXTENSIONS = [
    # Python
    ".py",
    # C/C++
    ".c", ".cpp", ".cc", ".cxx", ".h", ".hpp", ".hxx",
    # JavaScript/TypeScript
    ".js", ".jsx", ".ts", ".tsx",
    # Java
    ".java",
    # Go
    ".go",
    # Rust
    ".rs",
    # Ruby
    ".rb",
    # PHP
    ".php",
    # C#
    ".cs",
    # Swift
    ".swift",
    # Kotlin
    ".kt", ".kts",
    # Scala
    ".scala",
    # Shell
    ".sh", ".bash",
    # Config/Data
    ".json", ".yaml", ".yml", ".xml", ".toml",
    # Web
    ".html", ".css", ".scss", ".sass",
    # Markdown/Docs
    ".md", ".txt", ".rst"
]
MAX_FILE_SIZE_KB = 500  # Skip files larger than this
MAX_DEPTH = 10  # Maximum recursion depth for analysis

# ============================================
# Graph Settings
# ============================================
GRAPH_TYPES = [
    "file_dependency",
    "module_dependency", 
    "call_graph",
    "class_inheritance",
    "semantic_graph"
]

# ============================================
# Analysis Level Descriptions
# ============================================
ANALYSIS_LEVELS = {
    "high": "Overall architecture, main components, and system purpose",
    "medium": "Module interactions, data flows, and component relationships",
    "low": "Function-level details, code quality, and implementation specifics"
}
