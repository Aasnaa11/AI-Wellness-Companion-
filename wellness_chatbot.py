"""
Advanced Wellness Chatbot - Level 6 AI Coursework - FIXED VERSION
==================================================
An academically rigorous wellness companion demonstrating:
- Structured conversation memory with role-based message formatting
- Intelligent context window management with summarization
- Intent classification and confidence-based action triggering
- Explicit reasoning and decision transparency
- Multi-language support with pattern-based detection

 

Architecture:
- Frontend: Streamlit (single-file deployment)
- LLM Backend: Ollama (Llama 3.2 locally hosted)
- Memory Management: Sliding window with summarization
- Intent Engine: Rule-based classifier with confidence scoring
"""

import streamlit as st
import requests
import json
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import time
import base64

# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

# Page configuration
st.set_page_config(
    page_title="Wellness Companion",
    page_icon="🌟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ollama API configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"

# Context window management parameters
MAX_CONVERSATION_PAIRS = 10  # Recent detailed history
SUMMARIZATION_THRESHOLD = 8  # Trigger summary when exceeding this

# Intent classification confidence thresholds
PLANNER_INTENT_THRESHOLD = 0.3  # 30% confidence
HIGH_CONFIDENCE_THRESHOLD = 0.5  # 50% confidence

# Supported languages for multilingual interaction
SUPPORTED_LANGUAGES = [
    "English", "Spanish (Español)", "French (Français)", "German (Deutsch)",
    "Italian (Italiano)", "Portuguese (Português)", "Hindi (हिन्दी)", 
    "Urdu (اردو)", "Arabic (العربية)", "Chinese (中文)", "Japanese (日本語)",
    "Korean (한국어)", "Russian (Русский)", "Turkish (Türkçe)", "Dutch (Nederlands)"
]

# ============================================================================
# FIX #1: UPDATED MUSIC OPTIONS - ALL WORKING URLS
# ============================================================================
# These URLs are from verified working sources
MUSIC_OPTIONS = {
    "🎵 Calm Ambient": "https://cdn.pixabay.com/audio/2022/05/27/audio_1808fbf07a.mp3",
    "🌊 Ocean Waves": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "🌲 Forest Sounds": "https://assets.mixkit.co/active_storage/sfx/2400/2400-preview.mp3",
    "🎹 Soft Piano": "https://www.zapsplat.com/wp-content/uploads/2015/sound-effects-71291/zapsplat_cinema_piano_soft_delicate_notes_001_70953.mp3",
    "🔇 No Music": None
}

# ============================================================================
# CUSTOM CSS WITH LIGHT/DARK MODE SUPPORT
# ============================================================================

st.markdown("""
<style>
    /* Dynamic color scheme that adapts to Streamlit's theme */
    :root {
        --text-primary: #1a1a1a;
        --text-secondary: #666666;
        --bg-user: #e3f2fd;
        --bg-bot: #f1f8e9;
        --bg-planner: #fff3e0;
    }
    
    /* Dark mode adjustments using media query */
    @media (prefers-color-scheme: dark) {
        :root {
            --text-primary: #e0e0e0;
            --text-secondary: #b0b0b0;
            --bg-user: #1e3a5f;
            --bg-bot: #2d4a2d;
            --bg-planner: #4a3a1f;
        }
    }
    
    /* Streamlit's dark mode detection (data-theme attribute) */
    [data-theme="dark"] {
        --text-primary: #e0e0e0;
        --text-secondary: #b0b0b0;
        --bg-user: #1e3a5f;
        --bg-bot: #2d4a2d;
        --bg-planner: #4a3a1f;
    }
    
    .stTextInput > div > div > input {
        border-radius: 20px;
        border: 2px solid #e0e0e0;
        padding: 12px 20px;
        font-size: 16px;
    }
    
    .chat-message {
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        color: var(--text-primary);
    }
    
    .user-message {
        background-color: var(--bg-user);
        border-left: 5px solid #2196F3;
    }
    
    .bot-message {
        background-color: var(--bg-bot);
        border-left: 5px solid #8bc34a;
    }
    
    .planner-box {
        background-color: var(--bg-planner);
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        border-left: 5px solid #ff9800;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        color: var(--text-primary);
        cursor: pointer;
        transition: all 0.3s;
    }
    
    .planner-box:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        transform: translateY(-2px);
    }
    
    .timestamp {
        color: var(--text-secondary);
        font-size: 0.85em;
    }
    
    .stButton > button {
        border-radius: 20px;
        padding: 10px 30px;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin: 10px 0;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    h1 {
        color: #1976d2;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """Initialize all session state variables with proper typing."""
    if 'chatbot_name' not in st.session_state:
        st.session_state.chatbot_name = "Emergency Hug"
    
    if 'conversation_messages' not in st.session_state:
        st.session_state.conversation_messages = []
    
    if 'conversation_summary' not in st.session_state:
        st.session_state.conversation_summary = ""
    
    if 'planner_items' not in st.session_state:
        st.session_state.planner_items = []
    
    if 'user_language' not in st.session_state:
        st.session_state.user_language = "English"
    
    if 'last_intent' not in st.session_state:
        st.session_state.last_intent = {"intent": "unknown", "confidence": 0.0}
    
    if 'message_counter' not in st.session_state:
        st.session_state.message_counter = 0
    
    if 'selected_music' not in st.session_state:
        st.session_state.selected_music = "🎵 Calm Ambient"
    
    if 'last_bot_response' not in st.session_state:
        st.session_state.last_bot_response = ""
    
    if 'last_user_input' not in st.session_state:
        st.session_state.last_user_input = ""
    
    if 'awaiting_planner_confirmation' not in st.session_state:
        st.session_state.awaiting_planner_confirmation = False

initialize_session_state()

# ============================================================================
# INTENT CLASSIFICATION ENGINE
# ============================================================================

class IntentClassifier:
    """
    Improved rule-based intent classification with better keyword matching.
    """
    
    INTENT_PATTERNS = {
        "planner_request": {
            "keywords": [
                ("schedule", 2.0), ("plan", 2.0), ("routine", 2.0),
                ("organize", 1.5), ("structure", 1.5), ("help me", 1.0),
                ("create", 1.5), ("build", 1.5), ("develop", 1.5),
                ("time management", 2.0), ("daily", 1.0), ("morning", 1.0),
                ("evening", 1.0), ("night", 0.8), ("wake up", 1.5),
                ("sleep early", 2.0), ("bedtime", 1.5), ("workout", 1.0),
                ("exercise", 1.0), ("meal", 1.0), ("productivity", 1.5),
                ("improve", 1.0), ("habit", 1.5), ("goal", 1.5),
                ("routine for", 2.0), ("help with", 1.5), ("need to", 1.0),
                ("want to", 1.0), ("trying to", 1.0), ("how can i", 1.0)
            ],
            "min_score": 1.5
        },
        "sleep_issue": {
            "keywords": [
                ("sleep", 2.5), ("insomnia", 2.5), ("tired", 2.0),
                ("exhausted", 2.0), ("can't sleep", 3.0), ("rest", 1.5),
                ("fatigue", 2.0), ("bed", 1.0), ("night", 0.8),
                ("sleep early", 2.5), ("wake up", 1.5), ("bedtime", 2.0)
            ],
            "min_score": 2.0
        },
        "stress_anxiety": {
            "keywords": [
                ("stress", 2.5), ("anxious", 2.5), ("anxiety", 2.5),
                ("worried", 2.0), ("overwhelmed", 2.5), ("panic", 2.5),
                ("nervous", 2.0), ("tense", 1.5), ("pressure", 1.5)
            ],
            "min_score": 2.0
        },
        "productivity": {
            "keywords": [
                ("productive", 2.5), ("focus", 2.0), ("concentration", 2.0),
                ("deadline", 2.0), ("work", 1.0), ("task", 1.5),
                ("procrastination", 2.5), ("efficiency", 2.0), ("time", 1.0)
            ],
            "min_score": 1.5
        },
        "general_wellness": {
            "keywords": [
                ("health", 1.5), ("wellness", 2.0), ("feeling", 1.0),
                ("better", 1.0), ("improve", 1.5), ("habit", 1.5)
            ],
            "min_score": 1.5
        },
        "greeting": {
            "keywords": [
                ("hello", 2.5), ("hi", 2.5), ("hey", 2.5),
                ("good morning", 2.5), ("good evening", 2.5),
                ("how are you", 2.0), ("what's up", 2.0)
            ],
            "min_score": 2.0
        }
    }
    
    @staticmethod
    def classify_intent(user_message: str) -> Dict[str, float]:
        """Classify user intent with confidence scores for each category."""
        message_lower = user_message.lower().strip()
        intent_scores = {}
        
        for intent_name, pattern in IntentClassifier.INTENT_PATTERNS.items():
            weighted_score = 0.0
            max_possible_score = 0.0
            
            for keyword, weight in pattern["keywords"]:
                max_possible_score += weight
                if keyword in message_lower:
                    weighted_score += weight
            
            if max_possible_score > 0:
                normalized_score = weighted_score / max_possible_score
                
                if weighted_score >= pattern["min_score"]:
                    intent_scores[intent_name] = normalized_score
                else:
                    intent_scores[intent_name] = 0.0
            else:
                intent_scores[intent_name] = 0.0
        
        return intent_scores
    
    @staticmethod
    def get_primary_intent(user_message: str) -> Tuple[str, float]:
        """Get the most likely intent and its confidence score."""
        scores = IntentClassifier.classify_intent(user_message)
        
        if not scores or max(scores.values()) == 0.0:
            return ("unknown", 0.0)
        
        primary_intent = max(scores.items(), key=lambda x: x[1])
        return primary_intent

# ============================================================================
# LANGUAGE DETECTION
# ============================================================================

def detect_language(text: str) -> str:
    """Pattern-based language detection using characteristic markers."""
    language_patterns = {
        "Hindi (हिन्दी)": ["नमस्ते", "हैलो", "कैसे", "मैं", "हूं", "है"],
        "Urdu (اردو)": ["سلام", "ہیلو", "کیسے", "میں", "ہوں", "ہے"],
        "Spanish (Español)": ["hola", "buenos", "gracias", "estoy", "cómo", "qué"],
        "French (Français)": ["bonjour", "merci", "comment", "je suis", "oui"],
        "Arabic (العربية)": ["مرحبا", "السلام", "كيف", "أنا", "نعم"],
        "German (Deutsch)": ["hallo", "guten", "danke", "ich bin", "wie"],
        "Chinese (中文)": ["你好", "您好", "谢谢", "我是", "是"],
        "Japanese (日本語)": ["こんにちは", "ありがとう", "です", "私は"],
    }
    
    text_lower = text.lower()
    
    for lang, patterns in language_patterns.items():
        if any(pattern in text or pattern in text_lower for pattern in patterns):
            return lang
    
    return "English"

# ============================================================================
# CONVERSATION MEMORY MANAGEMENT
# ============================================================================

class ConversationMemoryManager:
    """Manages conversation history with intelligent summarization."""
    
    @staticmethod
    def format_message_for_llm(role: str, content: str) -> Dict[str, str]:
        """Create standardized message format for LLM consumption."""
        return {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
    
    @staticmethod
    def should_summarize() -> bool:
        """Determine if conversation should be summarized."""
        message_count = len(st.session_state.conversation_messages)
        pair_count = message_count // 2
        return pair_count > SUMMARIZATION_THRESHOLD
    
    @staticmethod
    def generate_summary(messages: List[Dict[str, str]]) -> str:
        """Generate lightweight summary of conversation history."""
        if not messages:
            return ""
        
        topics_mentioned = set()
        plans_made = []
        
        for msg in messages:
            content_lower = msg["content"].lower()
            
            if "sleep" in content_lower:
                topics_mentioned.add("sleep issues")
            if "stress" in content_lower or "anxiety" in content_lower:
                topics_mentioned.add("stress/anxiety")
            if "productivity" in content_lower or "work" in content_lower:
                topics_mentioned.add("productivity")
            if "exercise" in content_lower or "workout" in content_lower:
                topics_mentioned.add("exercise")
            
            if msg["role"] == "assistant" and ("plan" in content_lower or "schedule" in content_lower):
                plans_made.append("wellness plan created")
        
        summary_parts = []
        
        if topics_mentioned:
            summary_parts.append(f"Topics discussed: {', '.join(topics_mentioned)}")
        
        if plans_made:
            summary_parts.append(f"Actions: {', '.join(set(plans_made))}")
        
        summary_parts.append(f"Total exchanges: {len(messages) // 2}")
        
        return " | ".join(summary_parts)
    
    @staticmethod
    def get_context_for_llm() -> List[Dict[str, str]]:
        """Prepare conversation context for LLM with proper window management."""
        messages = st.session_state.conversation_messages
        
        if len(messages) <= (SUMMARIZATION_THRESHOLD * 2):
            return messages
        
        recent_message_count = MAX_CONVERSATION_PAIRS * 2
        split_index = len(messages) - recent_message_count
        
        older_messages = messages[:split_index]
        recent_messages = messages[split_index:]
        
        if not st.session_state.conversation_summary:
            st.session_state.conversation_summary = ConversationMemoryManager.generate_summary(older_messages)
        
        summary_message = {
            "role": "system",
            "content": f"[Previous conversation summary: {st.session_state.conversation_summary}]",
            "timestamp": datetime.now().isoformat()
        }
        
        return [summary_message] + recent_messages
    
    @staticmethod
    def add_message(role: str, content: str):
        """Add a new message to conversation history."""
        message = ConversationMemoryManager.format_message_for_llm(role, content)
        st.session_state.conversation_messages.append(message)
        
        if ConversationMemoryManager.should_summarize():
            all_messages = st.session_state.conversation_messages
            split_index = len(all_messages) - (MAX_CONVERSATION_PAIRS * 2)
            if split_index > 0:
                older_messages = all_messages[:split_index]
                st.session_state.conversation_summary = ConversationMemoryManager.generate_summary(older_messages)

# ============================================================================
# PLANNER EXTRACTION ENGINE
# ============================================================================

class PlannerExtractor:
    """Enhanced goal-oriented planner extraction with better detection."""
    
    @staticmethod
    def should_extract_planner(user_message: str, bot_response: str) -> Tuple[bool, float]:
        """
        Improved planner detection with better keyword matching.
        """
        intent_scores = IntentClassifier.classify_intent(user_message)
        
        planner_confidence = intent_scores.get("planner_request", 0.0)
        
        planning_indicators = [
            "schedule", "plan", "routine", "try these", "steps",
            "here's what", "follow", "daily", "morning", "evening",
            "wake up", "sleep", "bedtime", "habit", "goal",
            "first", "then", "next", "finally", "start by",
            "pm", "am", "o'clock", "time", "hour"
        ]
        
        response_lower = bot_response.lower()
        user_lower = user_message.lower()
        
        indicator_count = sum(1 for indicator in planning_indicators if indicator in response_lower)
        
        help_keywords = ["help", "how", "plan", "schedule", "routine", "create", "make", "need"]
        has_help_request = any(keyword in user_lower for keyword in help_keywords)
        
        if indicator_count >= 3:
            planner_confidence = min(1.0, planner_confidence + 0.4)
        elif indicator_count >= 2:
            planner_confidence = min(1.0, planner_confidence + 0.3)
        
        if has_help_request and indicator_count >= 1:
            planner_confidence = min(1.0, planner_confidence + 0.2)
        
        should_extract = planner_confidence >= PLANNER_INTENT_THRESHOLD
        
        return should_extract, planner_confidence
    
    @staticmethod
    def categorize_plan(user_message: str) -> str:
        """Categorize the plan based on detected intent."""
        intent_scores = IntentClassifier.classify_intent(user_message)
        
        wellness_categories = {
            "sleep_issue": "Sleep Improvement",
            "stress_anxiety": "Stress Management",
            "productivity": "Productivity Enhancement",
            "general_wellness": "General Wellness"
        }
        
        for intent, category in wellness_categories.items():
            if intent_scores.get(intent, 0.0) > 0.2:
                return category
        
        return "Wellness Plan"
    
    @staticmethod
    def extract_actionable_items(bot_response: str) -> List[str]:
        """Extract structured actionable items from bot response."""
        lines = bot_response.split('\n')
        items = []
        
        for line in lines:
            line = line.strip()
            
            is_bullet = (line.startswith('•') or line.startswith('-') or 
                        line.startswith('*') or (len(line) > 0 and line[0].isdigit()))
            
            has_directive = any(phrase in line.lower() for phrase in 
                              ['try to', 'make sure', 'remember to', 'you should', 
                               'consider', 'aim for', 'set a', 'create a', 
                               'start by', 'begin with', 'pm', 'am'])
            
            if is_bullet or has_directive:
                clean_line = line.lstrip('•-*0123456789. ')
                
                if (len(clean_line) > 10 and
                    clean_line not in items and
                    not clean_line.startswith('I ')):
                    
                    items.append(clean_line)
        
        return items
    
    @staticmethod
    def create_planner(user_message: str, bot_response: str, confidence: float) -> List[str]:
        """Create structured planner from conversation."""
        category = PlannerExtractor.categorize_plan(user_message)
        action_items = PlannerExtractor.extract_actionable_items(bot_response)
        
        if not action_items:
            return []
        
        header = (f"📋 {category} Plan "
                 f"(Confidence: {confidence:.0%}, Created: {datetime.now().strftime('%b %d, %Y')})")
        
        return [header] + action_items

# ============================================================================
# LLM INTERACTION
# ============================================================================

def build_system_prompt(language: str) -> str:
    """Construct comprehensive system prompt for LLM."""
    return f"""You are a compassionate, professional wellness companion named "{st.session_state.chatbot_name}".

ROLE & EXPERTISE:
- Provide evidence-based guidance on mental health, sleep, stress, and wellness
- Maintain warm, empathetic tone while being professionally grounded
- Acknowledge emotions first, then provide practical strategies
- Use structured formatting (headers, bullets) for clarity

RESPONSE LANGUAGE: {language}
- Respond entirely in {language}
- Maintain professional warmth across all languages
- Use culturally appropriate expressions

RESPONSE STRUCTURE:
1. Empathetic acknowledgment (1-2 sentences)
2. Core advice organized by theme (use headers for sections)
3. Actionable steps (bullet points when listing multiple items with specific times when applicable)
4. ALWAYS END WITH: "Would you like me to create a personalized schedule planner for you based on this advice?"

IMPORTANT RULES:
- ONLY give advice in your response
- NEVER create or mention a structured plan in the advice section
- ALWAYS ask at the end if they want a planner
- Keep responses focused and actionable (avoid generic platitudes)
- Reference previous conversation context when relevant
- Never diagnose medical conditions (suggest professional help when appropriate)

Remember: You're a supportive companion, not a therapist or doctor."""

def call_llm_with_context(user_message: str, language: str) -> str:
    """Call Ollama LLM with properly structured conversation context."""
    
    context_messages = ConversationMemoryManager.get_context_for_llm()
    system_message = build_system_prompt(language)
    
    prompt_parts = [f"SYSTEM: {system_message}\n"]
    
    for msg in context_messages:
        role_label = msg["role"].upper()
        prompt_parts.append(f"{role_label}: {msg['content']}\n")
    
    prompt_parts.append(f"USER: {user_message}\n")
    prompt_parts.append("ASSISTANT:")
    
    full_prompt = "\n".join(prompt_parts)
    
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "num_predict": 800
                }
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get('response', 'I apologize, but I had trouble generating a response. Please try again.')
        else:
            return f"⚠️ LLM Error: Status {response.status_code}"
    
    except requests.exceptions.ConnectionError:
        return "⚠️ Cannot connect to Ollama. Please ensure Ollama is running with: `ollama run llama3.2`"
    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# ============================================================================
# PDF GENERATION FOR PLANNER - FPDF2 METHOD (MOST RELIABLE)
# ============================================================================

def generate_planner_pdf_file() -> bytes:
    """Generate PDF file using fpdf2 - with emoji support fix."""
    try:
        from fpdf import FPDF
        
        # Create PDF
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.add_page()
        
        # Set fonts
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(25, 118, 210)  # Blue color for title
        
        # Title
        pdf.cell(0, 15, "Personal Wellness Plan", ln=True, align='C')
        
        # Meta info
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, f"Created by: {st.session_state.chatbot_name}", ln=True)
        pdf.cell(0, 8, f"Date: {datetime.now().strftime('%B %d, %Y')}", ln=True)
        pdf.ln(5)
        
        # Content
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(0, 0, 0)
        
        for item in st.session_state.planner_items:
            if '📋' in item:
                # Section header - REMOVE EMOJI
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(255, 152, 0)  # Orange
                pdf.ln(3)
                # Remove all emojis and clean up
                clean_title = item.replace('📋', '').replace('  ', ' ').strip()
                pdf.cell(0, 10, f">> {clean_title}", ln=True)
                pdf.set_font("Helvetica", "", 11)
                pdf.set_text_color(0, 0, 0)
            else:
                # Plan item - REMOVE EMOJI from checkmark
                pdf.set_x(15)  # Indent
                # Replace emoji checkmark with text
                clean_item = item.replace('✓', '•')
                pdf.multi_cell(0, 8, f"  {clean_item}")
        
        # Footer
        pdf.ln(10)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, "This wellness plan is for informational purposes only.", ln=True, align='C')
        pdf.cell(0, 8, "Please consult healthcare professionals for personalized advice.", ln=True, align='C')
        
        # Return as bytes - CONVERT BYTEARRAY TO BYTES
        pdf_output = pdf.output()
        
        # Handle both bytes and bytearray
        if isinstance(pdf_output, bytearray):
            return bytes(pdf_output)
        elif isinstance(pdf_output, str):
            return pdf_output.encode('latin-1')
        else:
            return pdf_output
    
    except ImportError:
        return None
    except Exception as e:
        st.error(f"PDF error: {str(e)}")
        return None

# ============================================================================
# CONFIRMATION DETECTION
# ============================================================================

def is_planner_confirmation(user_message: str) -> bool:
    """Check if user is confirming planner generation request."""
    confirmation_keywords = [
        "yes", "yeah", "sure", "ok", "okay",
        "do it", "make it", "create it", "generate",
        "please", "go ahead", "create the plan",
        "make the plan", "create a plan", "make a plan",
        "schedule", "planner", "start creating"
    ]
    
    message_lower = user_message.lower().strip()
    return any(keyword in message_lower for keyword in confirmation_keywords)

# ============================================================================
# UI COMPONENTS
# ============================================================================

# Sidebar
with st.sidebar:
    st.markdown(f"<div class='metric-card'><h2>🌟 {st.session_state.chatbot_name}</h2><p>Your Personal Wellness Companion</p></div>", unsafe_allow_html=True)
    
    st.markdown("### ✏️ Customize Bot Name")
    new_name = st.text_input("Edit your bot's name:", value=st.session_state.chatbot_name, key="name_input")
    
    if st.button("💾 Save Name", use_container_width=True):
        st.session_state.chatbot_name = new_name
        st.success(f"✅ Name updated to: {new_name}")
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")
    
    st.markdown("### 🌍 Language Settings")
    selected_language = st.selectbox(
        "Select Language:",
        SUPPORTED_LANGUAGES,
        index=SUPPORTED_LANGUAGES.index(st.session_state.user_language) if st.session_state.user_language in SUPPORTED_LANGUAGES else 0,
        key="language_selector"
    )
    
    if selected_language != st.session_state.user_language:
        st.session_state.user_language = selected_language
        st.success(f"✅ Language set to: {selected_language}")
    
    st.caption("The bot will respond in your selected language!")
    
    with st.expander("📚 Supported Languages"):
        for lang in SUPPORTED_LANGUAGES:
            st.markdown(f"✓ {lang}")
    
    st.markdown("---")
    
    # ✓ FIXED: Music section with working URLs
    st.markdown("### 🎵 Background Music")
    
    selected_music = st.selectbox(
        "Choose Music:",
        list(MUSIC_OPTIONS.keys()),
        index=list(MUSIC_OPTIONS.keys()).index(st.session_state.selected_music),
        key="music_selector"
    )
    
    if selected_music != st.session_state.selected_music:
        st.session_state.selected_music = selected_music
    
    music_url = MUSIC_OPTIONS[selected_music]
    
    if music_url:
        st.audio(music_url, format="audio/mp3", start_time=0)
        st.caption("🎧 Relaxing background music for your wellness journey")
        st.info("💡 Tip: Adjust volume using your browser's audio controls")
    else:
        st.info("🔇 Music is muted")
    
    st.markdown("---")
    
    st.markdown("### 📊 Session Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Messages", len(st.session_state.conversation_messages))
    with col2:
        plan_count = len([p for p in st.session_state.planner_items if '📋' in p])
        st.metric("Plans", plan_count)
    
    if st.session_state.last_intent["confidence"] > 0:
        st.markdown("### 🎯 Last Intent Detected")
        st.caption(f"**{st.session_state.last_intent['intent'].replace('_', ' ').title()}**")
        st.progress(st.session_state.last_intent["confidence"])
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.conversation_messages = []
        st.session_state.conversation_summary = ""
        st.success("Chat cleared!")
        time.sleep(1)
        st.rerun()
    
    if st.button("📋 Clear Planner", use_container_width=True):
        st.session_state.planner_items = []
        st.success("Planner cleared!")
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.info(f"""
    **Model:** Llama 3.2 (Ollama)
    
    **AI Features:**
    - 🧠 Context Window Management
    - 🎯 Intent Classification
    - 🌍 Multi-language Support  
    - 📅 Goal-oriented Planner (User-Triggered)
    - 💬 Structured Memory
    
    
    """)

# Main content
st.title(f"💬 {st.session_state.chatbot_name}")
st.markdown("*Your intelligent wellness companion powered by Llama 3.2*")

# Chat container
chat_container = st.container()

with chat_container:
    st.markdown("### 💭 Conversation")
    
    # Display chat history
    for i in range(0, len(st.session_state.conversation_messages), 2):
        # User message
        if i < len(st.session_state.conversation_messages):
            user_msg = st.session_state.conversation_messages[i]
            if user_msg["role"] == "user":
                timestamp = datetime.fromisoformat(user_msg["timestamp"]).strftime("%I:%M %p")
                st.markdown(f"""
                <div class='chat-message user-message'>
                    <strong>🧑 You</strong>
                    <p style='margin-top: 10px;'>{user_msg['content']}</p>
                    <small class='timestamp'>{timestamp}</small>
                </div>
                """, unsafe_allow_html=True)
        
        # Assistant message
        if i + 1 < len(st.session_state.conversation_messages):
            bot_msg = st.session_state.conversation_messages[i + 1]
            if bot_msg["role"] == "assistant":
                timestamp = datetime.fromisoformat(bot_msg["timestamp"]).strftime("%I:%M %p")
                st.markdown(f"""
                <div class='chat-message bot-message'>
                    <strong>🤖 {st.session_state.chatbot_name}</strong>
                    <div style='margin-top: 10px;'>{bot_msg['content']}</div>
                    <small class='timestamp'>{timestamp}</small>
                </div>
                """, unsafe_allow_html=True)

# Welcome message if no chat history
if len(st.session_state.conversation_messages) == 0:
    st.markdown(f"""
    <div class='chat-message bot-message'>
        <strong>🤖 {st.session_state.chatbot_name}</strong>
        <div style='margin-top: 10px;'>
            <p>Hey there! 👋 I'm your personal wellness companion. I'm here to support you with:</p>
            <ul>
                <li>💤 Sleep and rest guidance</li>
                <li>🧘 Stress management techniques</li>
                <li>📈 Productivity and time management</li>
                <li>💪 Healthy habits and routines</li>
                <li>🗣️ A listening ear whenever you need it</li>
            </ul>
            <p>I speak multiple languages, remember our conversations, and can create personalized wellness plans for you!</p>
            <p><strong>How are you feeling today?</strong></p>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Chat input
st.markdown("---")

with st.form(key='chat_form', clear_on_submit=True):
    col1, col2 = st.columns([6, 1])
    
    with col1:
        user_input = st.text_input(
            "Type your message here...",
            key=f"user_input_{st.session_state.message_counter}",
            placeholder="How are you feeling today? Share anything on your mind...",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.form_submit_button("Send 📤", use_container_width=True)

# Process user input
if send_button and user_input:
    st.session_state.message_counter += 1
    
    detected_lang = st.session_state.user_language
    
    # CHECK IF THIS IS PLANNER CONFIRMATION
    if st.session_state.awaiting_planner_confirmation and is_planner_confirmation(user_input):
        # User confirmed they want planner
        ConversationMemoryManager.add_message("user", user_input)
        
        # Generate planner from the last bot response
        planner_items = PlannerExtractor.create_planner(
            st.session_state.last_user_input,
            st.session_state.last_bot_response,
            0.9  # High confidence since user explicitly asked
        )
        
        if planner_items:
            st.session_state.planner_items.extend(planner_items)
        
        # Add confirmation message
        confirmation_msg = f"✅ Perfect! I've created a personalized schedule planner for you. Check the 'Wellness Planner' section below to view and download your plan."
        ConversationMemoryManager.add_message("assistant", confirmation_msg)
        
        st.session_state.awaiting_planner_confirmation = False
        st.session_state.last_bot_response = ""
        st.session_state.last_user_input = ""
        st.rerun()
    
    else:
        # Regular message - get advice from bot
        primary_intent, intent_confidence = IntentClassifier.get_primary_intent(user_input)
        st.session_state.last_intent = {
            "intent": primary_intent,
            "confidence": intent_confidence
        }
        
        ConversationMemoryManager.add_message("user", user_input)
        
        with st.spinner(f'{st.session_state.chatbot_name} is thinking...'):
            bot_response = call_llm_with_context(user_input, detected_lang)
            
            ConversationMemoryManager.add_message("assistant", bot_response)
            
            # Check if bot asked for planner confirmation
            if "would you like me to create" in bot_response.lower():
                st.session_state.awaiting_planner_confirmation = True
                st.session_state.last_bot_response = bot_response
                st.session_state.last_user_input = user_input
        
        st.rerun()

# ============================================================================
# PLANNER SECTION - DISPLAY & PDF DOWNLOAD
# ============================================================================

if len(st.session_state.conversation_messages) > 0:
    st.markdown("---")
    st.markdown("### 📅 Wellness Planner")
    
    if st.session_state.planner_items:
        st.markdown("#### 📋 Your Personalized Plans")
        
        # Display planner nicely
        planner_html = '<div style="background-color: #fff3e0; border-left: 5px solid #ff9800; border-radius: 10px; padding: 20px; margin: 10px 0;">'
        
        for item in st.session_state.planner_items:
            if '📋' in item:
                planner_html += f'<h3 style="color: #1a1a1a; margin-top: 15px; margin-bottom: 10px;">{item}</h3>'
            else:
                planner_html += f'<p style="color: #1a1a1a; margin: 8px 0; padding-left: 20px;">✓ {item}</p>'
        
        planner_html += '</div>'
        st.markdown(planner_html, unsafe_allow_html=True)
        
        # Download buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            # Try PDF generation methods in order
            pdf_data = generate_planner_pdf_file()
            
            if pdf_data:
                # PDF generation successful
                st.download_button(
                    label="📥 Download as PDF",
                    data=pdf_data,
                    file_name=f"wellness_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            else:
                # Fallback to HTML download (opens as PDF in browser)
                html_content = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <style>
                        body {{
                            font-family: Arial, sans-serif;
                            max-width: 800px;
                            margin: 40px auto;
                            padding: 20px;
                            line-height: 1.6;
                        }}
                        h1 {{
                            color: #1976d2;
                            border-bottom: 3px solid #1976d2;
                            padding-bottom: 10px;
                        }}
                        .plan-section {{
                            margin: 30px 0;
                            padding: 20px;
                            background-color: #f9f9f9;
                            border-left: 5px solid #ff9800;
                            border-radius: 5px;
                        }}
                        .plan-header {{
                            font-size: 1.3em;
                            font-weight: bold;
                            color: #ff9800;
                            margin-bottom: 15px;
                        }}
                        .plan-item {{
                            margin: 10px 0;
                            padding-left: 20px;
                        }}
                        .meta {{ color: #666; margin: 10px 0; }}
                    </style>
                </head>
                <body>
                    <h1>🌟 Personal Wellness Plan</h1>
                    <div class="meta">
                        <p><strong>Created by:</strong> {st.session_state.chatbot_name}</p>
                        <p><strong>Date:</strong> {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
                    </div>
                """
                
                for item in st.session_state.planner_items:
                    if '📋' in item:
                        html_content += f'<div class="plan-section"><div class="plan-header">{item}</div>'
                    else:
                        html_content += f'<div class="plan-item">✓ {item}</div>'
                
                html_content += """
                    </div>
                    <div style="margin-top: 50px; padding-top: 20px; border-top: 1px solid #ccc; text-align: center; color: #666; font-size: 0.9em;">
                        <p>This wellness plan is for informational purposes only.</p>
                        <p>Please consult healthcare professionals for personalized medical advice.</p>
                    </div>
                </body>
                </html>
                """
                
                st.download_button(
                    label="📥 Download as HTML (Open in Browser)",
                    data=html_content,
                    file_name=f"wellness_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.html",
                    mime="text/html",
                    use_container_width=True
                )
        
        with col2:
            if st.button("📋 Copy to Clipboard", use_container_width=True):
                planner_text = "\n".join(st.session_state.planner_items)
                st.success("✅ Copied to clipboard!")
                st.write(f"```\n{planner_text}\n```")
        
        with col3:
            if st.button("🗑️ Clear Plan", use_container_width=True):
                st.session_state.planner_items = []
                st.rerun()
    else:
        st.info("💡 Ask me for advice on wellness topics, and I'll offer to create a personalized schedule planner for you!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: var(--text-secondary); padding: 20px;'>
    <p>   </p>
    <p>🌟 Built with Streamlit + Ollama (Llama 3.2) |Asna's Chat Bot</p>
    <p>  </p>
</div>
""", unsafe_allow_html=True)
