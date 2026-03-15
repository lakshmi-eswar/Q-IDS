"""
Q-IDS AI Chatbot Service - Dynamic AI-Powered Assistant
Uses DeepSeek API for real-time, intelligent responses about the Q-IDS project.
"""

import json
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Try to import OpenAI (DeepSeek uses OpenAI-compatible API)
try:
    from openai import OpenAI
    DEEPSEEK_AVAILABLE = True
except ImportError:
    DEEPSEEK_AVAILABLE = False
    logger.warning("OpenAI package not installed. Run: pip install openai")


class QIDSChatbot:
    """
    AI-Powered Chatbot for Q-IDS system.
    Uses DeepSeek API for dynamic, real-time responses.
    """
    
    DEEPSEEK_BASE_URL = "https://api.deepseek.com"
    
    def __init__(self):
        """Initialize the chatbot with DeepSeek client."""
        self.conversation_history: Dict[str, List[Dict]] = {}
        self.system_context = {}
        self.client = None
        self.api_key = None
        self.model = "deepseek-chat"  # Default model
        
        # Load API key from config or environment
        self._load_api_key()
        
        # System prompt with Q-IDS knowledge
        self.system_prompt = self._build_system_prompt()
        
        logger.info(f"Q-IDS AI Chatbot initialized. DeepSeek available: {self.is_ai_enabled()}")
    
    def _load_api_key(self):
        """Load DeepSeek API key from config file or environment."""
        # Try config file first
        config_path = Path(__file__).parent / "ai_config.json"
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get("deepseek_api_key")
                    self.model = config.get("model", "deepseek-chat")
            except Exception as e:
                logger.error(f"Error loading AI config: {e}")
        
        # Try environment variable
        if not self.api_key:
            self.api_key = os.environ.get("DEEPSEEK_API_KEY")
        
        # Initialize DeepSeek client if key available
        if self.api_key and DEEPSEEK_AVAILABLE:
            try:
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.DEEPSEEK_BASE_URL
                )
                logger.info("DeepSeek client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize DeepSeek client: {e}")
                self.client = None
    
    def is_ai_enabled(self) -> bool:
        """Check if AI is properly configured."""
        return self.client is not None
    
    def configure_api_key(self, api_key: str, model: str = "deepseek-chat") -> bool:
        """Configure DeepSeek API key at runtime."""
        try:
            if not DEEPSEEK_AVAILABLE:
                logger.error("OpenAI package not installed")
                return False
            
            self.api_key = api_key
            self.model = model
            self.client = OpenAI(
                api_key=api_key,
                base_url=self.DEEPSEEK_BASE_URL
            )
            
            # Save to config file
            config_path = Path(__file__).parent / "ai_config.json"
            with open(config_path, 'w') as f:
                json.dump({
                    "deepseek_api_key": api_key,
                    "model": model
                }, f, indent=2)
            
            logger.info("DeepSeek API key configured successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to configure API key: {e}")
            return False
    
    def _build_system_prompt(self) -> str:
        """Build comprehensive system prompt with Q-IDS knowledge."""
        return """You are the AI Assistant for Q-IDS (Quantum-Inspired Intrusion Detection System), a cutting-edge cybersecurity platform that combines quantum computing concepts with classical machine learning for network intrusion detection.

## Your Role
You are an expert assistant that helps users understand and use the Q-IDS system. You can answer ANY question about the project, provide technical explanations, troubleshoot issues, and guide users through the system.

## Q-IDS Project Knowledge

### Overview
Q-IDS is a Quantum-Inspired Intrusion Detection System that uses:
- Quantum kernels for enhanced feature transformation
- Multiple ML models (SVM, Quantum SVM, Random Forest, MLP)
- Real-time network traffic analysis
- Live packet capture and analysis

### Technology Stack
- Backend: FastAPI (Python), Uvicorn
- Frontend: React, TypeScript, Vite, Tailwind CSS
- Quantum: Qiskit (QuantumCircuit, AerSimulator)
- ML: Scikit-learn (SVM, RandomForest, MLP)
- Database: SQLite (user auth, alerts)

### Supported Datasets
1. **NSL-KDD**: 41 features, attack types: Normal, DoS, Probe, R2L, U2R
2. **CIC-IDS2017**: 78 features, modern attack scenarios (DDoS, PortScan, Bot, Web attacks)
3. **UNSW-NB15**: 49 features, attack types: Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms
4. **Synthetic**: Auto-generated test data

### Machine Learning Models
1. **Classical SVM**: RBF kernel, C=1.0, gamma='scale' - Baseline classifier
2. **Quantum SVM**: Uses quantum kernel matrix K(x,y) = |⟨ψ(x)|ψ(y)⟩|² for enhanced classification
3. **Random Forest**: 100 estimators, max_depth=10 - Ensemble learning
4. **MLP Neural Network**: Hidden layers [64, 32], ReLU activation - Deep learning

### Quantum Components
1. **QuantumFeatureMap**: Encodes classical data into quantum states using angle encoding (RY gates) and entanglement (CZ gates)
2. **QuantumKernel**: Computes similarity in quantum Hilbert space: K(x,y) = |⟨ψ(x)|ψ(y)⟩|²
3. **QuantumFeatureSelector**: QAOA-inspired optimal feature selection

### Performance Metrics
- Accuracy: (TP+TN)/(TP+TN+FP+FN)
- Precision: TP/(TP+FP)
- Recall: TP/(TP+FN)
- F1-Score: 2*(Precision*Recall)/(Precision+Recall)
- ROC-AUC: Area under ROC curve
- FPR: False Positive Rate
- FNR: False Negative Rate

### Attack Types Detected
- DoS/DDoS: Denial of Service attacks
- Probe: Network scanning and reconnaissance
- R2L: Remote to Local attacks
- U2R: User to Root privilege escalation
- PortScan, BruteForce, SQL Injection, XSS, Backdoor, Botnet

### System Architecture
- Frontend (Port 3000): React dashboard with real-time visualization
- Backend (Port 8000): FastAPI REST API with WebSocket support
- Features: OTP authentication, alert management, live capture, model training

### API Endpoints
- /api/analyze - Traffic analysis
- /api/train - Model training
- /api/alerts - Alert management
- /api/traffic/metrics - Traffic statistics
- /api/capture/start|stop - Live capture control
- /api/auth/* - Authentication endpoints

### Workflow
1. Data Ingestion → 2. Preprocessing (scaling, encoding, PCA) → 3. Quantum Feature Transformation → 4. Model Training → 5. Detection → 6. Alerting → 7. Visualization

## Instructions
- Answer questions accurately based on the Q-IDS knowledge above
- For technical questions, provide detailed explanations with examples
- For troubleshooting, ask clarifying questions if needed
- Be helpful, concise, and professional
- If you don't know something specific about Q-IDS, say so honestly
- You can also answer general cybersecurity, ML, and quantum computing questions
- Format responses with markdown for better readability"""

    def update_system_context(self, context: Dict[str, Any]):
        """Update current system state for context-aware responses."""
        self.system_context.update(context)
    
    def _get_context_message(self) -> str:
        """Get current system context as a message."""
        if not self.system_context:
            return ""
        
        context_parts = ["\n\n## Current System Status:"]
        if self.system_context.get("active_model"):
            context_parts.append(f"- Active Model: {self.system_context['active_model']}")
        if self.system_context.get("model_metrics"):
            m = self.system_context["model_metrics"]
            context_parts.append(f"- Accuracy: {m.get('accuracy', 'N/A')}")
            context_parts.append(f"- Precision: {m.get('precision', 'N/A')}")
            context_parts.append(f"- Recall: {m.get('recall', 'N/A')}")
            context_parts.append(f"- F1-Score: {m.get('f1', 'N/A')}")
        if self.system_context.get("total_alerts"):
            context_parts.append(f"- Total Alerts: {self.system_context['total_alerts']}")
        
        return "\n".join(context_parts) if len(context_parts) > 1 else ""
    
    def _call_deepseek(self, user_id: str, message: str) -> str:
        """Call DeepSeek API to generate response."""
        try:
            # Build messages with conversation history
            messages = [
                {"role": "system", "content": self.system_prompt + self._get_context_message()}
            ]
            
            # Add conversation history (last 10 messages for context)
            if user_id in self.conversation_history:
                for msg in self.conversation_history[user_id][-10:]:
                    messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call DeepSeek API (OpenAI-compatible)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            error_str = str(e).lower()
            
            if "insufficient" in error_str or "quota" in error_str or "balance" in error_str:
                return """⚠️ **DeepSeek API Quota/Balance Issue**

Your DeepSeek API key may have insufficient balance. To fix this:

1. **Check balance**: Go to https://platform.deepseek.com/
2. **Top up credits** if needed

The AI Assistant requires an active DeepSeek API key with available balance."""
            
            elif "invalid" in error_str or "auth" in error_str:
                return """⚠️ **Invalid API Key**

The configured DeepSeek API key is invalid. Please:

1. Click the **key icon** above to open settings
2. Enter a valid DeepSeek API key from https://platform.deepseek.com/api_keys
3. Click "Enable AI Assistant" to save"""
            
            elif "rate" in error_str:
                return """⚠️ **Rate Limited**

Too many requests. Please wait a moment and try again."""
            
            else:
                return f"⚠️ **AI Error**\n\nI encountered an issue: {str(e)[:200]}\n\nPlease try again or check your API configuration."
    
    def _fallback_response(self, message: str) -> str:
        """Provide a fallback response when AI is not available."""
        return """⚠️ **AI Assistant Not Configured**

The AI chatbot requires a DeepSeek API key to provide dynamic responses.

**To enable AI responses:**
1. Get an API key from https://platform.deepseek.com/api_keys
2. Go to **Settings → AI Configuration** in the dashboard
3. Enter your DeepSeek API key and save

**Or set it via environment variable:**
```
set DEEPSEEK_API_KEY=your-api-key-here
```

In the meantime, here's what Q-IDS can do:
- **Datasets**: NSL-KDD, CIC-IDS2017, UNSW-NB15
- **Models**: SVM, Quantum SVM, Random Forest, MLP
- **Features**: Real-time traffic analysis, live capture, quantum kernels

Please configure the API key to unlock full AI assistance!"""
    
    def chat(self, user_id: str, message: str) -> Dict[str, Any]:
        """
        Process a chat message and generate a response.
        
        Args:
            user_id: Unique identifier for the user
            message: User's message
            
        Returns:
            Dictionary with response and metadata
        """
        # Initialize conversation history for new users
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        # Store user message
        self.conversation_history[user_id].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Generate response
        if self.is_ai_enabled():
            response = self._call_deepseek(user_id, message)
            intent = "ai_generated"
        else:
            response = self._fallback_response(message)
            intent = "fallback"
        
        # Store assistant response
        self.conversation_history[user_id].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only last 50 messages per user to manage memory
        if len(self.conversation_history[user_id]) > 100:
            self.conversation_history[user_id] = self.conversation_history[user_id][-100:]
        
        return {
            "response": response,
            "intent": intent,
            "keywords": [],
            "timestamp": datetime.now().isoformat(),
            "ai_enabled": self.is_ai_enabled(),
            "model": self.model if self.is_ai_enabled() else None
        }
    
    def get_conversation_history(self, user_id: str, limit: int = 20) -> List[Dict]:
        """Get conversation history for a user."""
        if user_id not in self.conversation_history:
            return []
        return self.conversation_history[user_id][-limit:]
    
    def clear_conversation(self, user_id: str) -> bool:
        """Clear conversation history for a user."""
        if user_id in self.conversation_history:
            self.conversation_history[user_id] = []
            return True
        return False
    
    def get_suggestions(self) -> List[str]:
        """Get suggested questions for users."""
        return [
            "What is Q-IDS and how does it work?",
            "Explain how the quantum kernel improves classification",
            "What's the difference between classical SVM and Quantum SVM?",
            "How can I improve the model accuracy?",
            "What datasets can I use for training?",
            "Explain the detection workflow step by step",
            "What types of attacks can Q-IDS detect?",
            "How does the live packet capture work?",
            "What performance metrics should I focus on?",
            "How do I troubleshoot false positives?"
        ]
    
    def get_status(self) -> Dict[str, Any]:
        """Get chatbot configuration status."""
        return {
            "ai_enabled": self.is_ai_enabled(),
            "model": self.model if self.is_ai_enabled() else None,
            "deepseek_installed": DEEPSEEK_AVAILABLE,
            "api_key_configured": self.api_key is not None
        }


# Global chatbot instance
chatbot = QIDSChatbot()
